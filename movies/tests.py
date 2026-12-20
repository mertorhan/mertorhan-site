import re
from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from core.testing import admin_form_verisi

from .models import Actor, Director, Review


class ReviewRuntimeTests(TestCase):
    """KB-115: sure alani (dakika)."""

    def test_runtime_bos_birakilabilir(self):
        # Sure girilmeden kayit olusabilmeli: runtime yalnizca filmler icin
        # (MO-31); dizilerde ve suresi bilinmeyen filmde bos kalir.
        review = Review.objects.create(title="Suresiz Film", body="Yorum.")
        # Bellekteki nesneye degil, veritabanindan geri okunan kayda bakiliyor;
        # yoksa test alanin kaydedildigini degil, Python nesnesine atandigini
        # olcmus olur.
        kayitli = Review.objects.get(pk=review.pk)
        self.assertIsNone(kayitli.runtime)

    def test_runtime_girilen_deger_geri_okunuyor(self):
        review = Review.objects.create(title="Sureli Film", body="Yorum.", runtime=142)
        kayitli = Review.objects.get(pk=review.pk)
        self.assertEqual(kayitli.runtime, 142)

    def test_runtime_negatif_deger_kabul_etmiyor(self):
        # PositiveIntegerField dogrulayicisini model katmaninda tasir;
        # admin formu da bu yoldan gectigi icin full_clean() ile olculuyor.
        review = Review(title="Eksi Sure", body="Yorum.", runtime=-1)
        with self.assertRaises(ValidationError) as ctx:
            review.full_clean()
        self.assertIn("runtime", ctx.exception.error_dict)


class ReviewSayacAlanlariTests(TestCase):
    """MO-31: dizi suresinin carpanlari (izlenen bolum, bolum suresi)."""

    ALANLAR = ("episodes_watched", "episode_runtime")

    def test_bos_birakilabilir(self):
        review = Review.objects.create(title="Bos Dizi", body="Yorum.")
        # runtime testlerindeki kalip: veritabanindan geri okunan kayda bak.
        kayitli = Review.objects.get(pk=review.pk)
        self.assertIsNone(kayitli.episodes_watched)
        self.assertIsNone(kayitli.episode_runtime)

    def test_dolu_deger_geri_okunuyor(self):
        review = Review.objects.create(
            title="Dolu Dizi", body="Yorum.", content_type="dizi",
            episodes_watched=8, episode_runtime=45,
        )
        kayitli = Review.objects.get(pk=review.pk)
        self.assertEqual(kayitli.episodes_watched, 8)
        self.assertEqual(kayitli.episode_runtime, 45)

    def test_sifir_full_clean_de_reddediliyor(self):
        # 0 PositiveIntegerField icin GECERLI (>= 0); reddeden MinValueValidator(1).
        # Validator kaldirilirsa bu test kirilmali.
        for alan in self.ALANLAR:
            with self.subTest(alan=alan):
                review = Review(title="Sifir", body="Yorum.", **{alan: 0})
                with self.assertRaises(ValidationError) as ctx:
                    review.full_clean()
                self.assertIn(alan, ctx.exception.error_dict)


class ReviewAdminBolumSayisiTests(TestCase):
    """
    MO-31: admin formu da 0'i reddediyor.

    full_clean testi modeli olcer; bu sinif admin'in o dogrulamayi
    gercekten cagirdigini (ModelForm._post_clean -> full_clean) olcer.
    """

    def setUp(self):
        yonetici = User.objects.create_superuser("yonetici", password="x")
        self.client.force_login(yonetici)
        self.review = Review.objects.create(title="Dizi", slug="dizi", body="Y.", content_type="dizi")
        self.url = reverse("admin:movies_review_change", args=[self.review.pk])

    def _kaydet(self, episodes_watched):
        veri = admin_form_verisi(self.client.get(self.url))
        veri["episodes_watched"] = episodes_watched
        return self.client.post(self.url, veri)

    def test_gecerli_deger_kaydediliyor(self):
        # Kontrol testi: POST verisi saglam mi? Bu gecmezse asagidaki
        # "0 kaydedilmedi" testi yanlis sebeple (bozuk POST) gecebilirdi.
        yanit = self._kaydet("8")
        self.assertEqual(yanit.status_code, 302)
        self.review.refresh_from_db()
        self.assertEqual(self.review.episodes_watched, 8)

    def test_sifir_reddediliyor(self):
        yanit = self._kaydet("0")
        # Basarili kayit 302 ile yonlendirir; hata varsa form 200 ile geri gelir.
        self.assertEqual(yanit.status_code, 200)
        self.assertIn("episodes_watched", yanit.context["adminform"].form.errors)
        self.review.refresh_from_db()
        self.assertIsNone(self.review.episodes_watched)


class ReviewOzetTests(TestCase):
    """KB-115: liste sayfasi ustundeki ozet satiri."""

    def _ozet(self, sorgu=""):
        """
        Sayfayi cagirir, ozet listesini {etiket: sayi} sozlugune cevirir.
        Testler sayilari view'in urettigi haliyle okusun diye context
        uzerinden gidiliyor.
        """
        yanit = self.client.get(reverse("review_list") + sorgu)
        self.assertEqual(yanit.status_code, 200)
        return {oge["etiket"]: oge["sayi"] for oge in yanit.context["ozet"]}

    def test_film_sayisi_dogru(self):
        for i in range(3):
            Review.objects.create(title=f"Film {i}", slug=f"film-{i}", body="Yorum.")
        self.assertEqual(self._ozet()["FİLM"], 3)

    def test_runtime_bos_kayitlar_saat_toplamina_girmiyor(self):
        Review.objects.create(title="Sureli", slug="sureli", body="Y.", runtime=120)
        Review.objects.create(title="Suresiz", slug="suresiz", body="Y.")
        ozet = self._ozet()
        self.assertEqual(ozet["FİLM"], 2)
        self.assertEqual(ozet["SAAT"], 2)

    def test_doksan_dakika_iki_saat(self):
        # 90 dk = 1,5 saat -> 2. Bu test yuvarlama YONUNU olcer, yontemi
        # degil: round() de ayni sonucu verir. Yontemi civileyen test
        # test_yuzelli_dakika_uc_saat.
        Review.objects.create(title="Doksan", slug="doksan", body="Y.", runtime=90)
        self.assertEqual(self._ozet()["SAAT"], 2)

    def test_seksendokuz_dakika_bir_saat(self):
        Review.objects.create(title="Seksendokuz", slug="seksendokuz", body="Y.", runtime=89)
        self.assertEqual(self._ozet()["SAAT"], 1)

    def test_yuzelli_dakika_uc_saat(self):
        # Tek ayirt edici durum: 150 dk = 2,5 saat.
        # round(2.5) == 2 (bankaci yuvarlamasi), bizim formul 3 verir.
        # Bu test kirilmadan (dakika + 30) // 60 degistirilemez.
        Review.objects.create(title="Yuzelli", slug="yuzelli", body="Y.", runtime=150)
        self.assertEqual(self._ozet()["SAAT"], 3)

    def test_yayinda_olmayan_kayit_hicbir_sayaca_girmiyor(self):
        yonetmen = Director.objects.create(name="Gizli Yönetmen")
        gizli = Review.objects.create(
            title="Gizli", slug="gizli", body="Y.", runtime=600, is_published=False
        )
        gizli.directors.add(yonetmen)
        Review.objects.create(title="Acik", slug="acik", body="Y.", runtime=60)

        ozet = self._ozet()
        self.assertEqual(ozet["FİLM"], 1)
        self.assertEqual(ozet["SAAT"], 1)
        self.assertNotIn("YÖNETMEN", ozet)

    def test_filtre_uygulaninca_sayilar_degismiyor(self):
        # SABIT SAYAC: ustteki Film/Dizi secimi grid'i suzer, sayaci DEGIL.
        Review.objects.create(title="Bir Film", slug="bir-film", body="Y.", content_type="film")
        Review.objects.create(title="Bir Dizi", slug="bir-dizi", body="Y.", content_type="dizi")
        Review.objects.create(title="Iki Dizi", slug="iki-dizi", body="Y.", content_type="dizi")

        for sorgu in ("", "?tur=dizi", "?tur=film"):
            with self.subTest(sorgu=sorgu):
                ozet = self._ozet(sorgu)
                self.assertEqual(ozet["FİLM"], 1)
                self.assertEqual(ozet["DİZİ"], 2)

    def test_sifir_olan_istatistik_listede_yok(self):
        # Hic yonetmen iliskisi girilmemis: "0 YÖNETMEN" basilmamali.
        Review.objects.create(title="Yalniz", slug="yalniz", body="Y.")
        ozet = self._ozet()
        self.assertIn("FİLM", ozet)
        self.assertNotIn("YÖNETMEN", ozet)
        self.assertNotIn("SAAT", ozet)


class ReviewDetailKunyeTests(TestCase):
    """KB-1234: kunye etiketi."""

    def test_oyuncu_etiketi_oyuncular(self):
        # Kunye artik tum oyunculari basiyor; etiket "Başrol" kalmamali.
        oyuncu = Actor.objects.create(name="Bir Oyuncu")
        review = Review.objects.create(title="Oyunculu", slug="oyunculu", body="Y.")
        review.actors.add(oyuncu)

        yanit = self.client.get(reverse("review_detail", args=[review.slug]))
        self.assertContains(yanit, "Oyuncular")
        self.assertNotContains(yanit, "Başrol")


class ReviewSayfaNotuTests(TestCase):
    """MO-30: liste sayfasi ustundeki ozet kutusunun maddeleri."""

    YENI_MADDELER = [
        "İzlediğim filmleri ve dizileri buraya not ediyorum. Buranın benim için en büyük işlevi hafıza.",
        "Zaman zaman geri dönüp bakmak hoşuma gidiyor: ne zaman ne izlemişim, hangisi bende nasıl bir iz bırakmış, önerir miyim, tekrar izler miyim?",
        "Yönetmenleri, oyuncuları ve senaristleri de not ediyorum. Böylece sevdiğim isimleri zamanla kendiliğinden keşfediyorum.",
    ]

    def test_yeni_maddeler_var_eski_madde_yok(self):
        yanit = self.client.get(reverse("review_list"))
        self.assertEqual(yanit.status_code, 200)
        for madde in self.YENI_MADDELER:
            self.assertContains(yanit, madde)
        self.assertNotContains(yanit, "Film eleştirmeni değilim")


class ReviewFiltreBaslikTests(TestCase):
    """MO-32: filtre basligi ve tek acik panel."""

    def setUp(self):
        # Mevcut test verisinde watched_at dolu kayit yok; secenegi olmayan
        # filtre gizlendigi icin yil filtresi gorunsun diye bir kayit kuruluyor.
        Review.objects.create(
            title="Tarihli", slug="tarihli", body="Y.", watched_at=date(2025, 5, 1)
        )
        self.yanit = self.client.get(reverse("review_list"))
        self.assertEqual(self.yanit.status_code, 200)

    def test_izledigim_yil_basligi(self):
        self.assertContains(self.yanit, "İzlediğim yıl")
        self.assertNotContains(self.yanit, "İzleme yılı")

    def test_filtre_panelleri_name_filtre_tasiyor(self):
        html = self.yanit.content.decode()
        etiketler = re.findall(r'<details[^>]*class="filtre-oge[^"]*"[^>]*>', html)
        # Bos liste her kontrolu sahte gecirir; once panel oldugundan emin ol.
        self.assertTrue(etiketler)
        for etiket in etiketler:
            self.assertIn('name="filtre"', etiket)
