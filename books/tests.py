import re
from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from core.testing import admin_form_verisi

from .models import Author, Book, Publisher, Translator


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


class BookAdminSayfaSayisiTests(TestCase):
    """
    MO-31: admin formu da 0'i reddediyor.

    full_clean testi modeli olcer; bu sinif admin'in o dogrulamayi
    gercekten cagirdigini (ModelForm._post_clean -> full_clean) olcer.
    """

    def setUp(self):
        yonetici = User.objects.create_superuser("yonetici", password="x")
        self.client.force_login(yonetici)
        self.kitap = Book.objects.create(title="Kitap", slug="kitap", author="Yazar", body="Ozet.")
        self.url = reverse("admin:books_book_change", args=[self.kitap.pk])

    def _kaydet(self, page_count):
        veri = admin_form_verisi(self.client.get(self.url))
        veri["page_count"] = page_count
        return self.client.post(self.url, veri)

    def test_gecerli_deger_kaydediliyor(self):
        # Kontrol testi: POST verisi saglam mi? Bu gecmezse asagidaki
        # "0 kaydedilmedi" testi yanlis sebeple (bozuk POST) gecebilirdi.
        yanit = self._kaydet("320")
        self.assertEqual(yanit.status_code, 302)
        self.kitap.refresh_from_db()
        self.assertEqual(self.kitap.page_count, 320)

    def test_sifir_reddediliyor(self):
        yanit = self._kaydet("0")
        # Basarili kayit 302 ile yonlendirir; hata varsa form 200 ile geri gelir.
        self.assertEqual(yanit.status_code, 200)
        self.assertIn("page_count", yanit.context["adminform"].form.errors)
        self.kitap.refresh_from_db()
        self.assertIsNone(self.kitap.page_count)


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


class BookSayacTests(TestCase):
    """MO-37: KİTAP · YAZAR · ÇEVİRMEN · YAYINEVİ · SAYFA."""

    # Kalitim DEGIL: BookOzetTests'in testleri burada tekrar kosmasin.
    _ozet = BookOzetTests._ozet

    def setUp(self):
        self._sira = 0

    def _kitap(self, **alanlar):
        self._sira += 1
        alanlar.setdefault("title", f"Kitap {self._sira}")
        alanlar.setdefault("slug", f"kitap-{self._sira}")
        alanlar.setdefault("author", "Yazar")
        alanlar.setdefault("body", "Ozet.")
        return Book.objects.create(**alanlar)

    def test_cevirmen_farkli_kisi_sayiyor(self):
        ortak = Translator.objects.create(name="Ortak Çevirmen")
        tek = Translator.objects.create(name="Tek Çevirmen")
        bir, iki = self._kitap(), self._kitap()
        bir.translators.add(ortak, tek)
        iki.translators.add(ortak)
        self.assertEqual(self._ozet()["ÇEVİRMEN"], 2)

    def test_cevirmensiz_kitap_cevirmen_sayisini_degistirmiyor(self):
        # Turkce yazilmis kitap: cevirmeni yok, "0" ya da "bilinmiyor"
        # olarak sayilmaz.
        self._kitap().translators.add(Translator.objects.create(name="Çevirmen"))
        self._kitap()   # cevirmensiz
        ozet = self._ozet()
        self.assertEqual(ozet["KİTAP"], 2)
        self.assertEqual(ozet["ÇEVİRMEN"], 1)

    def test_yayinevi_farkli_kayit_sayiyor(self):
        a = Publisher.objects.create(name="Yayınevi A")
        b = Publisher.objects.create(name="Yayınevi B")
        self._kitap(publisher=a)
        self._kitap(publisher=a)
        self._kitap(publisher=b)
        self._kitap()   # yayinevsiz
        self.assertEqual(self._ozet()["YAYINEVİ"], 2)

    def test_sayfa_toplami_bos_olanlar_disarida(self):
        self._kitap(page_count=320)
        self._kitap(page_count=180)
        self._kitap()   # sayfa sayisi bos
        self.assertEqual(self._ozet()["SAYFA"], 500)

    def test_yayinda_olmayan_kitap_sayilmiyor(self):
        gizli = self._kitap(
            page_count=900, is_published=False,
            publisher=Publisher.objects.create(name="Gizli Yayınevi"),
        )
        gizli.translators.add(Translator.objects.create(name="Gizli Çevirmen"))
        self._kitap(page_count=100)
        ozet = self._ozet()
        self.assertEqual(ozet["SAYFA"], 100)
        self.assertNotIn("ÇEVİRMEN", ozet)
        self.assertNotIn("YAYINEVİ", ozet)

    def test_sayac_sirasi(self):
        kitap = self._kitap(
            page_count=200, publisher=Publisher.objects.create(name="P")
        )
        kitap.authors.add(Author.objects.create(name="A"))
        kitap.translators.add(Translator.objects.create(name="T"))
        self.assertEqual(
            list(self._ozet()),
            ["KİTAP", "YAZAR", "ÇEVİRMEN", "YAYINEVİ", "SAYFA"],
        )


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
