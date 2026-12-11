# Canlıya çıkış (PythonAnywhere)

Adımlar **sırasıyla** uygulanır. Ortam bilgisi için: [kunye.md](kunye.md)

1. **Bash konsolunu aç ve sanal ortamı etkinleştir** — İLK ADIM, atlanamaz.
   ```bash
   workon mertorhan-env
   ```
   _Neden:_ Sanal ortam açık değilse sonraki `pip` ve `manage.py` komutları
   sistemin Python'uyla, yanlış paketlerle çalışır.

2. **Kodu çek**
   ```bash
   cd ~/mertorhan-site && git pull
   ```
   _Neden:_ Sunucudaki kod, `main` dalındaki son hâle getirilir.

3. **`requirements.txt` değiştiyse paketleri kur**
   ```bash
   pip install -r requirements.txt
   ```
   _Neden:_ Yeni ya da sürümü değişen paket kurulmazsa site import hatasıyla açılmaz.

4. **Migration varsa: önce veritabanı yedeği, sonra migrate**
   ```bash
   bash scripts/yedek.sh force
   python manage.py migrate
   ```
   _Neden:_ Migration veritabanını kalıcı değiştirir; geri dönüş yolu ancak
   öncesinde alınmış yedektir (`force`, betiğin "yalnızca Pazartesi" kontrolünü
   atlar; yedek `~/backups`'a düşer).

   _Not:_ Betik medya klasörünü de arşivler ve her türden yalnızca son 8
   yedeği tutar; fazlasını siler. Haftalık zamanlanmış görev de aynı
   betiği kullanır (KB-17).

5. **Statik dosya değiştiyse topla**
   ```bash
   python manage.py collectstatic --noinput
   ```
   _Neden:_ Canlıda CSS/JS/görseller `staticfiles/`'tan sunulur; toplanmazsa eski hâl görünür.

6. **Web sekmesi → Reload**
   _Neden:_ Uygulama yeniden başlatılmadan çalışan süreç eski kodu kullanmaya devam eder.

7. **Canlıda sert yenileme (Cmd+Shift+R) ile kontrol**
   _Neden:_ Tarayıcı önbelleği eski CSS/JS'i gösterip değişikliği gizleyebilir.

---

**Kart Done'a ancak 7. adımdan sonra çekilir.**
