from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User, Group
from django.utils import timezone

from .models import Mutargy, Velemeny


class MutargyListViewTests(TestCase):
    def setUp(self):
        # 7 műtárgy, hogy legyen pagináció
        for i in range(7):
            Mutargy.objects.create(
                megnevezes=f'Targy {i}',
                kategoria='festmeny',
                indulo_ar=1000,
                arveres_ideje=timezone.now()
            )

    def test_mutargyak_pagination(self):
        """
        A mutargyak nézet pagináljon: 5 elem / oldal,
        és legyen következő oldal.
        """
        url = reverse('mutargyak')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        # paginate_by = 5
        self.assertEqual(len(resp.context['mutargyak']), 5)
        self.assertTrue(resp.context['page_obj'].has_next)


class LicitalasTests(TestCase):
    def setUp(self):
        self.mutargy = Mutargy.objects.create(
            megnevezes='Teszt tárgy',
            kategoria='ekszer',
            indulo_ar=2000,
            arveres_ideje=timezone.now()
        )

    def test_licitalas_requires_login(self):
        """
        A licitalas URL csak login után elérhető (login_required).
        """
        url = reverse('licitalas', kwargs={'mutargy_id': self.mutargy.id})
        resp = self.client.get(url)
        # login_required -> redirect a loginra
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/login', resp.url)


class ArverezoPermissionTests(TestCase):
    def setUp(self):
        self.mutargy = Mutargy.objects.create(
            megnevezes='Teszt tárgy',
            kategoria='porcelan',
            indulo_ar=3000,
            arveres_ideje=timezone.now()
        )
        # sima user
        self.user = User.objects.create_user(
            username='user', password='pwd12345'
        )
        # árverező user
        self.arverezo = User.objects.create_user(
            username='arverezo', password='pwd12345'
        )
        group = Group.objects.create(name='Arverezok')
        self.arverezo.groups.add(group)

    def test_sima_user_nem_indithat_aukciot(self):
        """
        Sima user 403-as hibát kap, ha aukciót próbál indítani.
        """
        self.client.login(username='user', password='pwd12345')
        url = reverse('aukcio_inditasa', kwargs={'mutargy_id': self.mutargy.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 403)

    def test_arverezo_indithat_aukciot(self):
        """
        Arverezok csoportban lévő user el tudja indítani az aukciót.
        """
        self.client.login(username='arverezo', password='pwd12345')
        url = reverse('aukcio_inditasa', kwargs={'mutargy_id': self.mutargy.id})
        resp = self.client.get(url)
        # indítás után redirect (pl. licitalas oldalra)
        self.assertEqual(resp.status_code, 302)
        self.mutargy.refresh_from_db()
        self.assertTrue(self.mutargy.aukcio_aktiv)

class VelemenyKuldesTests(TestCase):
    def test_velemeny_get_megjelenik_form(self):
        """
        GET kérésre a vélemény oldal 200-as kóddal töltődik be,
        és a context-ben van egy form.
        """
        url = reverse('velemeny')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('form', resp.context)

    def test_velemeny_post_letrehoz_bejegyzest(self):
        """
        Valid POST kérésre új Velemeny rekord jön létre,
        és redirect történik.
        """
        url = reverse('velemeny')
        data = {
            'nev': 'Teszt Elek',
            'email': 'teszt@example.com',
            'uzenet': 'Ez egy teszt vélemény.'
        }
        resp = self.client.post(url, data=data)
        # form valid -> redirect vissza a velemeny oldalra
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Velemeny.objects.count(), 1)
        velemeny = Velemeny.objects.first()
        self.assertEqual(velemeny.nev, 'Teszt Elek')

class LicitalasBusinessTests(TestCase):
    def setUp(self):
        # felhasználó, aki licitálni fog
        self.user = User.objects.create_user(
            username='licitalo', password='pwd12345'
        )
        # aktív aukciós tárgy
        self.mutargy = Mutargy.objects.create(
            megnevezes='Licitálható tárgy',
            kategoria='ekszer',
            indulo_ar=2000,
            arveres_ideje=timezone.now(),
            aukcio_aktiv=True,
            aukcio_lezarva=False,
            aktualis_ar=2000,
        )

    def test_sikeres_licit_frissiti_arat_es_vevot(self):
        """
        Sikeres licit után a mutargy.aktualis_ar és
        mutargy.jelenlegi_vevo frissül.
        """
        self.client.login(username='licitalo', password='pwd12345')

        url = reverse('licitalas', kwargs={'mutargy_id': self.mutargy.id})
        resp = self.client.post(url, data={'osszeg': 2500})

        # sikeres licit után redirect (ugyanarra az oldalra)
        self.assertEqual(resp.status_code, 302)

        self.mutargy.refresh_from_db()
        self.assertEqual(self.mutargy.aktualis_ar, 2500)
        self.assertEqual(self.mutargy.jelenlegi_vevo, self.user)
