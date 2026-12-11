# Teknik künye

Projenin kalıcı teknik bilgisi. Sürümler `requirements.txt`'ten, uygulamalar
`config/settings.py` → `INSTALLED_APPS` ve her uygulamanın `models.py`
dosyasından alınmıştır. Bunlar değişirse bu dosya da güncellenir.

## Stack ve sürümler

Kaynak: `requirements.txt`

| Paket | Sürüm |
|---|---|
| Django | 6.0.6 |
| djangorestframework | 3.18.0 |
| pillow | 12.2.0 |
| python-decouple | 3.8 |
| markdown-it-py | 4.2.0 |
| mdurl | 0.1.2 |
| asgiref | 3.11.1 |
| sqlparse | 0.5.5 |

- **Veritabanı:** SQLite (`db.sqlite3`, `config/settings.py` → `DATABASES`)
- **Saat dilimi:** `Europe/Istanbul` (`TIME_ZONE`)
- **Python sürümü:** _(depodaki dosyalarda belirtilmemiş)_

## Uygulamalar

Kaynak: `INSTALLED_APPS` (yerel uygulamalar + `rest_framework`)

| App | İçerik |
|---|---|
| `core` | Profil (Profile), deneyimler (Experience), film/kitap puan kriterleri (RatingCriterion), iletişim mesajları (ContactMessage); ana sayfa ve hakkında sayfaları (`home`, `about` view'ları); site iskeleti `core/templates/base.html` |
| `blog` | Yazılar (BlogPost), kategoriler (Category), yazı içi bloklar (PostSection) |
| `gallery` | Fotoğraflar (Photo, EXIF alanları ve küçük görsel), fotoğraf kategorileri (PhotoCategory); görsel optimizasyon `gallery/imaging.py`; yönetim komutları `optimize_photos` (fotoğrafları küçültür, küçük kopya üretir) ve `foto_boyutlari` (`image_width` / `image_height` alanlarını doldurur) |
| `guide` | Gezi rotaları/mekânlar (Guide) ve koordinatlı durakları (GuideStop) |
| `movies` | Film/dizi incelemeleri (Review) + Director, Screenwriter, Actor, Genre, ReviewScore |
| `books` | Kitaplar (Book) + Author, Translator, Publisher, Genre, BookScore, BookQuote |
| `api` | Model yok. DRF ile salt-okur uçlar: blog, movies, books, photos ve `filters/*` |

## URL kökleri

Kaynak: `config/urls.py`

| Adres | Uygulama |
|---|---|
| admin | Adres `.env`'deki `ADMIN_URL` ile belirlenir (depo public, gerçek adres yazılmaz) |
| `/blog/` | blog |
| `/gallery/` | gallery |
| `/guide/` | guide |
| `/filmler/` | movies |
| `/kitaplar/` | books |
| `/api/v1/` | api |
| `/favicon.ico` | static dosyaya yönlendirme |
| `/` | core — **her zaman en altta kalmalı**, üste alınırsa diğer adresleri yutar |

## Ortamlar

| Ortam | Yol | Sanal ortam |
|---|---|---|
| Yerel | `~/Desktop/mertorhan-site` | proje içinde (`venv/`) |
| Canlı (PythonAnywhere) | `~/mertorhan-site` | `mertorhan-env` |

- **Depo:** `github.com/mertorhan/mertorhan-site` · ana dal `main` · **public**

Canlıya çıkış adımları: [deploy.md](deploy.md)

## Bilinen tuzaklar

- **API adresi www ile çalışır:** `https://www.mertorhan.com/api/v1/`
  — www'suz adres 404 veriyor. _(6 Eylül 2026'da curl ile ölçüldü.)_
- **Yerel veritabanı canlıdan geride.** Tasarım işlerinde yereldeki görüntü
  canlıyı yansıtmayabilir.
- **Site geneli Referrer-Policy: `same-origin`** (Django varsayılanı;
  `settings.py`'de `SECURE_REFERRER_POLICY` tanımlı değil). Dışarıdan kaynak
  çeken entegrasyonlar buna takılabilir. Eylül'de rehber haritası bu yüzden
  403 almıştı. Harita için istisna şablonda tanımlı:
  `guide/templates/guide/guide_detail.html` → `referrerPolicy: 'strict-origin-when-cross-origin'`.
