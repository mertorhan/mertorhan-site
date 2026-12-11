# Kararlar

Bu dosya projede alınan kararların kaydıdır.

- Her karar `K-x` numarası ve tarihle yazılır.
- Yeni karar **en alta** eklenir.
- Eski karar **silinmez**. Bir karar değişirse yeni bir karar yazılır ve
  eskisinin altına "Yerine K-y geçti" notu düşülür.

Her kayıtta şu alanlar bulunur: **Tarih · Karar · Gerekçe · Etkisi · Kaynak**

---

## K-1 — Mobil uygulamadan vazgeçildi

- **Tarih:** 2026-12-11
- **Karar:** Mobil uygulamadan vazgeçildi. `mertorhan-app` geliştirilmeyecek.
- **Gerekçe:** Belirtilmedi.
- **Etkisi:** `mertorhan-app` arşivlenecek (MO-11). `api` uygulamasının
  geleceği ayrı bir karar konusu (MO-13).
- **Kaynak:** Jira MO-3

## K-2 — İş takibi Jira MO projesine taşındı

- **Tarih:** 2026-12-11
- **Karar:** İş takibi Jira'da MO projesine taşındı. Eski KB projesi (başka bir
  Atlassian sitesinde) bırakıldı. Eski commit'lerdeki `KB-x` numaraları o
  siteye aittir.
- **Gerekçe:** Bu oturuma bağlı Atlassian sitesinde eski KB projesi yok; mobil
  kararıyla eski kartların önemli kısmı geçersizleşti.
- **Etkisi:** Dal adları ve commit mesajları bundan sonra `MO-x` ile başlar.
- **Kaynak:** Jira MO-2

## K-3 — Kararlar ve kalıcı teknik bilgi depoda tutulur

- **Tarih:** 2026-12-11
- **Karar:** Kararlar ve kalıcı teknik bilgi depoda, `docs/` altında tutulur.
  Confluence yalnızca buraya yönlendiren bir sayfadır.
- **Gerekçe:** Dengem projesiyle aynı düzen (Mert'in seçimi); Claude Code
  kararları depodan doğrudan okuyabilir.
- **Etkisi:** Bir bilgi tek yerde yaşar: `docs/kararlar.md`, `docs/kunye.md`,
  `docs/deploy.md`.
- **Kaynak:** Jira MO-9

## K-4 — api uygulaması ve Django REST Framework kaldırıldı

- **Tarih:** 2026-12-11
- **Karar:** `api` uygulaması ve Django REST Framework kaldırıldı.
- **Gerekçe:** Mobil uygulama bırakıldı (K-1), `api`'nin başka kullanıcısı
  yok. Mert: "kodu azaltmak ve ucu azaltmak için".
- **Etkisi:** `/api/v1/` artık yok; www'suz adresteki API 404 sorunu
  (eski KB-103) da düştü.
- **Kaynak:** Jira MO-13, MO-20
