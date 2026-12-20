import re
from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Author, Book


class BookSayfaSayisiTests(TestCase):
    """MO-31: sayfa sayisi alani."""

    def test_bos_birakilabilir(self):
        kitap = Book.objects.create(title="Sayfasiz", author="Yazar", body="Ozet.")
        # Veritabanindan geri okunan kayda bakiliyor, bellekteki nesneye degil.
        self.assertIsNone(Book.objects.get(pk=kitap.pk).page_count)

    def test_dolu_deger_geri_okunuyor(self):
        kitap = Book.objects.create(
            title="Sayfali", author="Yazar", body="Ozet.", page_count=320
        )
        self.assertEqual(Book.objects.get(pk=kitap.pk).page_count, 320)

    def test_sifir_full_clean_de_reddediliyor(self):
        # 0 PositiveIntegerField icin GECERLI (>= 0); reddeden MinValueValidator(1).
        kitap = Book(title="Sifir", author="Yazar", body="Ozet.", page_count=0)
        with self.assertRaises(ValidationError) as ctx:
            kitap.full_clean()
        self.assertIn("page_count", ctx.exception.error_dict)


class BookOzetTests(TestCase):
    """KB-115: liste sayfasi ustundeki ozet satiri."""

    def _ozet(self, sorgu=""):
        """
        Sayfayi cagirir, ozet listesini {etiket: sayi} sozlugune cevirir.
        Testler sayilari view'in urettigi haliyle okusun diye context
        uzerinden gidiliyor.
        """
        yanit = self.client.get(reverse("book_list") + sorgu)
        self.assertEqual(yanit.status_code, 200)
        return {oge["etiket"]: oge["sayi"] for oge in yanit.context["ozet"]}

    def test_kitap_sayisi_dogru(self):
        for i in range(3):
            Book.objects.create(
                title=f"Kitap {i}", slug=f"kitap-{i}", author="Yazar", body="Ozet."
            )
        self.assertEqual(self._ozet()["KİTAP"], 3)

    def test_yazar_sayisi_dogru(self):
        yazar = Author.objects.create(name="Tek Yazar")
        # Hicbir kitaba baglanmayan yazar: sayaca girmemeli.
        Author.objects.create(name="Öteki Yazar")
        for i in range(2):
            kitap = Book.objects.create(
                title=f"Kitap {i}", slug=f"kitap-{i}", author="Yazar", body="Ozet."
            )
            kitap.authors.add(yazar)

        ozet = self._ozet()
        self.assertEqual(ozet["KİTAP"], 2)
        # Ayni yazar iki kitapta 1 sayilir, "Öteki Yazar" hic sayilmaz.
        self.assertEqual(ozet["YAZAR"], 1)

    def test_yayinda_olmayan_kitap_sayilmiyor(self):
        yazar = Author.objects.create(name="Gizli Yazar")
        gizli = Book.objects.create(
            title="Gizli", slug="gizli", author="Yazar", body="Ozet.", is_published=False
        )
        gizli.authors.add(yazar)
        Book.objects.create(title="Acik", slug="acik", author="Yazar", body="Ozet.")

        ozet = self._ozet()
        self.assertEqual(ozet["KİTAP"], 1)
        self.assertNotIn("YAZAR", ozet)

    def test_sifir_olan_istatistik_listede_yok(self):
        # Hic yazar iliskisi girilmemis: "0 YAZAR" basilmamali.
        Book.objects.create(title="Yalniz", slug="yalniz", author="Yazar", body="Ozet.")
        ozet = self._ozet()
        self.assertIn("KİTAP", ozet)
        self.assertNotIn("YAZAR", ozet)


class BookSayfaNotuTests(TestCase):
    """MO-30: liste sayfasi ustundeki ozet kutusunun maddeleri."""

    YENI_MADDELER = [
        "Okuduğum kitapları buraya not ediyorum. Buranın benim için en büyük işlevi hafıza.",
        "Zaman zaman geri dönüp bakmak hoşuma gidiyor: ne zaman ne okumuşum, hangisi bende nasıl bir iz bırakmış, nerelerin altını çizmişim, önerir miyim, yeniden okur muyum?",
        "Yazarları, çevirmenleri ve yayınevlerini de not ediyorum. Böylece sevdiğim yazarları ve güvendiğim çevirmenleri zamanla kendiliğinden keşfediyorum.",
    ]

    def test_yeni_maddeler_var_eski_madde_yok(self):
        yanit = self.client.get(reverse("book_list"))
        self.assertEqual(yanit.status_code, 200)
        for madde in self.YENI_MADDELER:
            self.assertContains(yanit, madde)
        self.assertNotContains(yanit, "Kitap eleştirmeni değilim")


class BookFiltreBaslikTests(TestCase):
    """MO-32: filtre basligi ve tek acik panel."""

    def setUp(self):
        # Mevcut test verisinde read_at dolu kayit yok; secenegi olmayan
        # filtre gizlendigi icin yil filtresi gorunsun diye bir kayit kuruluyor.
        Book.objects.create(
            title="Tarihli", slug="tarihli", author="Yazar", body="Ozet.",
            read_at=date(2025, 5, 1),
        )
        self.yanit = self.client.get(reverse("book_list"))
        self.assertEqual(self.yanit.status_code, 200)

    def test_okudugum_yil_basligi(self):
        self.assertContains(self.yanit, "Okuduğum yıl")
        self.assertNotContains(self.yanit, "Okuma yılı")

    def test_filtre_panelleri_name_filtre_tasiyor(self):
        html = self.yanit.content.decode()
        etiketler = re.findall(r'<details[^>]*class="filtre-oge[^"]*"[^>]*>', html)
        # Bos liste her kontrolu sahte gecirir; once panel oldugundan emin ol.
        self.assertTrue(etiketler)
        for etiket in etiketler:
            self.assertIn('name="filtre"', etiket)
