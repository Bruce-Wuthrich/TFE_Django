from datetime import time, timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Reservation, Restaurant, Slot


class RestaurantModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="restaurateur",
            password="mot-de-passe-test",
        )

    def test_la_capacite_doit_etre_superieure_a_zero(self):
        restaurant = Restaurant(
            owner=self.user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=0,
        )

        with self.assertRaises(ValidationError):
            restaurant.full_clean()

    def test_un_restaurant_valide_peut_etre_enregistre(self):
        restaurant = Restaurant(
            owner=self.user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=50,
        )

        restaurant.full_clean()
        restaurant.save()

        self.assertEqual(str(restaurant), "Bistro Horizon")
        self.assertTrue(restaurant.active)


class SlotModelTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="restaurateur",
            password="mot-de-passe-test",
        )
        self.restaurant = Restaurant.objects.create(
            owner=user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=50,
        )
        self.date = timezone.localdate() + timedelta(days=2)

    def test_l_heure_de_fin_doit_etre_apres_le_debut(self):
        slot = Slot(
            restaurant=self.restaurant,
            date=self.date,
            start_time=time(18, 0),
            end_time=time(17, 0),
        )

        with self.assertRaises(ValidationError):
            slot.full_clean()

    def test_un_creneau_de_douze_a_vingt_deux_heures_est_valide(self):
        slot = Slot(
            restaurant=self.restaurant,
            date=self.date,
            start_time=time(12, 0),
            end_time=time(22, 0),
        )

        slot.full_clean()

    def test_un_creneau_ne_peut_pas_depasser_dix_heures(self):
        slot = Slot(
            restaurant=self.restaurant,
            date=self.date,
            start_time=time(11, 0),
            end_time=time(22, 0),
        )

        with self.assertRaises(ValidationError):
            slot.full_clean()

    def test_deux_creneaux_ne_peuvent_pas_se_chevaucher(self):
        Slot.objects.create(
            restaurant=self.restaurant,
            date=self.date,
            start_time=time(18, 0),
            end_time=time(20, 0),
        )
        second_slot = Slot(
            restaurant=self.restaurant,
            date=self.date,
            start_time=time(19, 0),
            end_time=time(21, 0),
        )

        with self.assertRaises(ValidationError):
            second_slot.full_clean()

    def test_deux_creneaux_qui_se_suivent_sont_valides(self):
        Slot.objects.create(
            restaurant=self.restaurant,
            date=self.date,
            start_time=time(18, 0),
            end_time=time(20, 0),
        )
        second_slot = Slot(
            restaurant=self.restaurant,
            date=self.date,
            start_time=time(20, 0),
            end_time=time(22, 0),
        )

        second_slot.full_clean()


class ReservationModelTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="restaurateur",
            password="mot-de-passe-test",
        )
        self.restaurant = Restaurant.objects.create(
            owner=user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=6,
        )
        self.slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )

    def make_reservation(self, **changes):
        values = {
            "slot": self.slot,
            "first_name": "Bruce",
            "last_name": "Wuthrich",
            "email": "bruce@example.test",
            "phone": "+32 400 00 00 00",
            "party_size": 2,
        }
        values.update(changes)
        return Reservation(**values)

    def test_une_reference_unique_est_creee_automatiquement(self):
        first = self.make_reservation()
        second = self.make_reservation()

        self.assertTrue(first.reference.startswith("RZV-"))
        self.assertNotEqual(first.reference, second.reference)

    def test_le_nombre_de_personnes_doit_etre_superieur_a_zero(self):
        reservation = self.make_reservation(party_size=0)

        with self.assertRaises(ValidationError):
            reservation.full_clean()

    def test_la_capacite_restante_ne_peut_pas_etre_depassee(self):
        Reservation.objects.create(
            slot=self.slot,
            first_name="Alice",
            last_name="Test",
            email="alice@example.test",
            phone="010000000",
            party_size=4,
        )
        reservation = self.make_reservation(party_size=3)

        with self.assertRaises(ValidationError):
            reservation.full_clean()

    def test_une_reservation_en_attente_bloque_les_places(self):
        Reservation.objects.create(
            slot=self.slot,
            first_name="Alice",
            last_name="Test",
            email="alice@example.test",
            phone="010000000",
            party_size=4,
        )

        self.assertEqual(self.slot.remaining_places, 2)

    def test_une_reservation_refusee_libere_les_places(self):
        Reservation.objects.create(
            slot=self.slot,
            first_name="Alice",
            last_name="Test",
            email="alice@example.test",
            phone="010000000",
            party_size=4,
            status=Reservation.Status.REFUSED,
        )

        self.assertEqual(self.slot.remaining_places, 6)

    def test_annulation_autorisee_exactement_vingt_quatre_heures_avant(self):
        reservation = self.make_reservation()
        now = self.slot.start_at - timedelta(hours=24)

        self.assertTrue(reservation.can_cancel(now=now))

    def test_annulation_refusee_a_moins_de_vingt_quatre_heures(self):
        reservation = self.make_reservation()
        now = self.slot.start_at - timedelta(hours=23, minutes=59)

        self.assertFalse(reservation.can_cancel(now=now))

    def test_seule_une_demande_en_attente_peut_etre_acceptee(self):
        reservation = self.make_reservation(status=Reservation.Status.REFUSED)

        with self.assertRaises(ValidationError):
            reservation.accept()


class PublicBookingTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="restaurateur",
            password="mot-de-passe-test",
        )
        self.restaurant = Restaurant.objects.create(
            owner=user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=6,
        )
        self.slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )

    def test_l_accueil_affiche_le_restaurant_et_les_creneaux(self):
        response = self.client.get(
            reverse("reservations:home"),
            {"date": self.slot.date.isoformat()},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bistro Horizon")
        self.assertContains(response, "18:00")
        self.assertContains(response, "6 places")

    def test_un_formulaire_valide_cree_une_demande_en_attente(self):
        response = self.client.post(
            reverse("reservations:book", args=[self.slot.pk]),
            {
                "first_name": "Bruce",
                "last_name": "Wuthrich",
                "email": "bruce@example.test",
                "phone": "+32 400 00 00 00",
                "party_size": 4,
            },
        )

        reservation = Reservation.objects.get()
        self.assertRedirects(
            response,
            reverse("reservations:reservation_detail", args=[reservation.reference]),
        )
        self.assertEqual(reservation.status, Reservation.Status.PENDING)
        self.assertEqual(self.slot.remaining_places, 2)

    def test_le_formulaire_refuse_un_groupe_trop_grand(self):
        response = self.client.post(
            reverse("reservations:book", args=[self.slot.pk]),
            {
                "first_name": "Bruce",
                "last_name": "Wuthrich",
                "email": "bruce@example.test",
                "phone": "+32 400 00 00 00",
                "party_size": 7,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Il ne reste pas assez de places")
        self.assertFalse(Reservation.objects.exists())

    def test_la_confirmation_ne_montre_pas_les_coordonnees_du_client(self):
        reservation = Reservation.objects.create(
            slot=self.slot,
            first_name="Bruce",
            last_name="Wuthrich",
            email="secret@example.test",
            phone="+32 400 00 00 00",
            party_size=2,
        )

        response = self.client.get(
            reverse("reservations:reservation_detail", args=[reservation.reference]),
        )

        self.assertContains(response, reservation.reference)
        self.assertNotContains(response, "secret@example.test")
        self.assertNotContains(response, "+32 400 00 00 00")


class RestaurateurAreaTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="restaurateur",
            password="mot-de-passe-test",
        )
        self.restaurant = Restaurant.objects.create(
            owner=self.user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=6,
        )
        self.slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )
        self.reservation = Reservation.objects.create(
            slot=self.slot,
            first_name="Bruce",
            last_name="Wuthrich",
            email="bruce@example.test",
            phone="+32 400 00 00 00",
            party_size=4,
        )

    def test_le_tableau_de_bord_demande_une_connexion(self):
        response = self.client.get(reverse("reservations:dashboard"))

        self.assertRedirects(
            response,
            f"{reverse('reservations:login')}?next={reverse('reservations:dashboard')}",
        )

    def test_le_restaurateur_peut_se_connecter(self):
        response = self.client.post(
            reverse("reservations:login"),
            {"username": "restaurateur", "password": "mot-de-passe-test"},
        )

        self.assertRedirects(response, reverse("reservations:dashboard"))

    def test_le_tableau_de_bord_affiche_les_demandes(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("reservations:dashboard"))

        self.assertContains(response, self.reservation.reference)
        self.assertContains(response, "Bruce Wuthrich")
        self.assertContains(response, "En attente")

    def test_le_restaurateur_peut_accepter_une_demande(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("reservations:accept", args=[self.reservation.pk]),
        )

        self.reservation.refresh_from_db()
        self.assertRedirects(
            response,
            reverse("reservations:manager_reservation_detail", args=[self.reservation.pk]),
        )
        self.assertEqual(self.reservation.status, Reservation.Status.ACCEPTED)

    def test_le_restaurateur_peut_refuser_et_liberer_les_places(self):
        self.client.force_login(self.user)

        self.client.post(reverse("reservations:refuse", args=[self.reservation.pk]))

        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.status, Reservation.Status.REFUSED)
        self.assertEqual(self.slot.remaining_places, 6)

    def test_un_autre_restaurateur_ne_peut_pas_voir_la_demande(self):
        other_user = get_user_model().objects.create_user(
            username="autre",
            password="mot-de-passe-test",
        )
        Restaurant.objects.create(
            owner=other_user,
            name="Autre restaurant",
            address="Autre adresse",
            phone="030000000",
            email="autre@example.test",
            capacity=10,
        )
        self.client.force_login(other_user)

        response = self.client.get(
            reverse(
                "reservations:manager_reservation_detail",
                args=[self.reservation.pk],
            ),
        )

        self.assertEqual(response.status_code, 404)

    def test_une_decision_refuse_les_requetes_get(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("reservations:accept", args=[self.reservation.pk]),
        )

        self.assertEqual(response.status_code, 405)


class PublicTrackingTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="restaurateur")
        self.restaurant = Restaurant.objects.create(
            owner=user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=6,
        )
        self.slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )
        self.reservation = Reservation.objects.create(
            slot=self.slot,
            first_name="Bruce",
            last_name="Wuthrich",
            email="bruce@example.test",
            phone="+32 400 00 00 00",
            party_size=4,
        )

    def test_la_page_de_suivi_affiche_le_formulaire(self):
        response = self.client.get(reverse("reservations:tracking"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gérer ma réservation")
        self.assertContains(response, "Référence")

    def test_une_reference_valide_redirige_vers_la_reservation(self):
        response = self.client.post(
            reverse("reservations:tracking"),
            {"reference": self.reservation.reference.lower()},
        )

        self.assertRedirects(
            response,
            reverse(
                "reservations:reservation_detail",
                args=[self.reservation.reference],
            ),
        )

    def test_une_reference_inconnue_ne_divulgue_aucune_donnee(self):
        response = self.client.post(
            reverse("reservations:tracking"),
            {"reference": "RZV-INCONNUE0000"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Référence introuvable")
        self.assertNotContains(response, "Bruce")
        self.assertNotContains(response, "bruce@example.test")

    def test_le_client_peut_annuler_avant_24_heures(self):
        response = self.client.post(
            reverse(
                "reservations:cancel",
                args=[self.reservation.reference],
            ),
        )

        self.reservation.refresh_from_db()
        self.assertRedirects(
            response,
            reverse(
                "reservations:reservation_detail",
                args=[self.reservation.reference],
            ),
        )
        self.assertEqual(self.reservation.status, Reservation.Status.CANCELLED)
        self.assertEqual(self.slot.remaining_places, 6)

    def test_annulation_est_bloquee_a_moins_de_24_heures(self):
        target = timezone.localtime() + timedelta(hours=23)
        late_slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=target.date(),
            start_time=target.time(),
            end_time=(target + timedelta(hours=2)).time(),
        )
        reservation = Reservation.objects.create(
            slot=late_slot,
            first_name="Client",
            last_name="Tardif",
            email="client@example.test",
            phone="020000001",
            party_size=2,
        )

        response = self.client.post(
            reverse("reservations:cancel", args=[reservation.reference]),
            follow=True,
        )

        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.PENDING)
        self.assertContains(response, "ne peut plus être annulée")

    def test_annulation_refuse_les_requetes_get(self):
        response = self.client.get(
            reverse("reservations:cancel", args=[self.reservation.reference]),
        )

        self.assertEqual(response.status_code, 405)


class SecurityRegressionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="proprietaire")
        self.restaurant = Restaurant.objects.create(
            owner=self.user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=10,
        )

    def test_une_date_apres_j_plus_14_ne_montre_aucun_creneau(self):
        forbidden_date = timezone.localdate() + timedelta(days=15)
        Slot.objects.create(
            restaurant=self.restaurant,
            date=forbidden_date,
            start_time=time(22, 0),
            end_time=time(23, 0),
        )

        response = self.client.get(
            reverse("reservations:home"),
            {"date": forbidden_date.isoformat()},
        )

        self.assertNotContains(response, "22:00")
        self.assertContains(response, "date autorisée")

    def test_la_reference_contient_au_moins_80_bits_aleatoires(self):
        slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )

        reservation = Reservation(slot=slot)

        self.assertRegex(reservation.reference, r"^RZV-[A-HJ-NP-Z2-9]{16}$")

    def test_annulation_est_protegee_par_csrf(self):
        slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )
        reservation = Reservation.objects.create(
            slot=slot,
            first_name="Bruce",
            last_name="Wuthrich",
            email="bruce@example.test",
            phone="020000001",
            party_size=2,
        )
        csrf_client = Client(enforce_csrf_checks=True)

        response = csrf_client.post(
            reverse("reservations:cancel", args=[reservation.reference]),
        )

        reservation.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(reservation.status, Reservation.Status.PENDING)

    def test_decision_restaurateur_est_protegee_par_csrf(self):
        slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )
        reservation = Reservation.objects.create(
            slot=slot,
            first_name="Bruce",
            last_name="Wuthrich",
            email="bruce@example.test",
            phone="020000001",
            party_size=2,
        )
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)

        response = csrf_client.post(
            reverse("reservations:accept", args=[reservation.pk]),
        )

        reservation.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(reservation.status, Reservation.Status.PENDING)

    def test_capacite_ne_peut_pas_descendre_sous_les_places_occupees(self):
        slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )
        Reservation.objects.create(
            slot=slot,
            first_name="Grand",
            last_name="Groupe",
            email="groupe@example.test",
            phone="020000001",
            party_size=8,
        )
        self.restaurant.capacity = 7

        with self.assertRaises(ValidationError):
            self.restaurant.full_clean()


class SlotManagementTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="gestionnaire",
            password="mot-de-passe-test",
        )
        self.restaurant = Restaurant.objects.create(
            owner=self.user,
            name="Bistro Horizon",
            address="12 rue Exemple",
            phone="020000000",
            email="contact@example.test",
            capacity=20,
        )
        self.slot = Slot.objects.create(
            restaurant=self.restaurant,
            date=timezone.localdate() + timedelta(days=2),
            start_time=time(18, 0),
            end_time=time(21, 0),
        )

    def test_la_liste_des_creneaux_demande_une_connexion(self):
        response = self.client.get(reverse("reservations:slot_list"))

        self.assertRedirects(
            response,
            f"{reverse('reservations:login')}?next={reverse('reservations:slot_list')}",
        )

    def test_le_restaurateur_ne_voit_que_ses_creneaux(self):
        other_user = get_user_model().objects.create_user(username="autre-gestionnaire")
        other_restaurant = Restaurant.objects.create(
            owner=other_user,
            name="Autre restaurant",
            address="Autre adresse",
            phone="030000000",
            email="autre@example.test",
            capacity=10,
        )
        other_slot = Slot.objects.create(
            restaurant=other_restaurant,
            date=timezone.localdate() + timedelta(days=3),
            start_time=time(12, 0),
            end_time=time(14, 0),
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse("reservations:slot_list"))

        self.assertContains(response, self.slot.date.strftime("%d/%m/%Y"))
        self.assertNotContains(response, other_slot.date.strftime("%d/%m/%Y"))

    def test_le_restaurateur_peut_creer_un_creneau(self):
        self.client.force_login(self.user)
        slot_date = timezone.localdate() + timedelta(days=3)

        response = self.client.post(
            reverse("reservations:slot_create"),
            {
                "date": slot_date.isoformat(),
                "start_time": "12:00",
                "end_time": "14:00",
            },
        )

        created_slot = Slot.objects.get(date=slot_date)
        self.assertRedirects(response, reverse("reservations:slot_list"))
        self.assertEqual(created_slot.restaurant, self.restaurant)
        self.assertTrue(created_slot.active)

    def test_un_creneau_passe_est_refuse(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("reservations:slot_create"),
            {
                "date": (timezone.localdate() - timedelta(days=1)).isoformat(),
                "start_time": "12:00",
                "end_time": "14:00",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "date ne peut pas être passée")
        self.assertEqual(Slot.objects.count(), 1)

    def test_un_creneau_qui_se_chevauche_est_refuse(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("reservations:slot_create"),
            {
                "date": self.slot.date.isoformat(),
                "start_time": "19:00",
                "end_time": "20:00",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "chevauche un créneau existant")
        self.assertEqual(Slot.objects.count(), 1)

    def test_activation_du_creneau_utilise_post(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("reservations:slot_toggle", args=[self.slot.pk]),
        )

        self.assertEqual(response.status_code, 405)

    def test_le_restaurateur_peut_desactiver_son_creneau(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("reservations:slot_toggle", args=[self.slot.pk]),
        )

        self.slot.refresh_from_db()
        self.assertRedirects(response, reverse("reservations:slot_list"))
        self.assertFalse(self.slot.active)

    def test_un_restaurateur_ne_peut_pas_modifier_un_autre_creneau(self):
        other_user = get_user_model().objects.create_user(username="autre")
        Restaurant.objects.create(
            owner=other_user,
            name="Autre restaurant",
            address="Autre adresse",
            phone="030000000",
            email="autre@example.test",
            capacity=10,
        )
        self.client.force_login(other_user)

        response = self.client.post(
            reverse("reservations:slot_toggle", args=[self.slot.pk]),
        )

        self.slot.refresh_from_db()
        self.assertEqual(response.status_code, 404)
        self.assertTrue(self.slot.active)

    def test_activation_du_creneau_est_protegee_par_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)

        response = csrf_client.post(
            reverse("reservations:slot_toggle", args=[self.slot.pk]),
        )

        self.slot.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertTrue(self.slot.active)


class DemoDataCommandTests(TestCase):
    def test_la_commande_cree_des_donnees_sans_mot_de_passe(self):
        output = StringIO()

        call_command("load_demo", stdout=output)

        user = get_user_model().objects.get(username="demo_restaurateur")
        restaurant = Restaurant.objects.get(owner=user)
        self.assertFalse(user.has_usable_password())
        self.assertEqual(restaurant.slots.count(), 14)
        self.assertEqual(
            list(
                restaurant.slots.order_by()
                .values_list("start_time", "end_time")
                .distinct()
            ),
            [(time(12, 0), time(22, 0))],
        )
        self.assertEqual(
            set(restaurant.slots.values_list("date", flat=True)),
            {
                timezone.localdate() + timedelta(days=day)
                for day in range(1, 15)
            },
        )
        self.assertEqual(Reservation.objects.filter(slot__restaurant=restaurant).count(), 4)
        self.assertSetEqual(
            set(
                Reservation.objects.filter(slot__restaurant=restaurant).values_list(
                    "status",
                    flat=True,
                )
            ),
            {
                Reservation.Status.PENDING,
                Reservation.Status.ACCEPTED,
                Reservation.Status.REFUSED,
                Reservation.Status.CANCELLED,
            },
        )
        self.assertIn("changepassword demo_restaurateur", output.getvalue())

    def test_la_commande_peut_etre_relancee_sans_doublons(self):
        call_command("load_demo", stdout=StringIO())
        call_command("load_demo", stdout=StringIO())

        self.assertEqual(Restaurant.objects.count(), 1)
        self.assertEqual(Slot.objects.count(), 14)
        self.assertEqual(Reservation.objects.count(), 4)
