"""
core/testing.py
Testlerde paylasilan yardimcilar. Uygulama kodu buradan bir sey import etmez.
"""


def admin_form_verisi(yanit):
    """
    Admin degistirme sayfasindaki formu, tarayicinin gonderecegi haliyle
    POST verisine cevirir: ana form + her inline'in management form'u ve
    satirlari.

    Neden elle yazilmis bir sozluk degil: admin sayfasi inline'lar
    (puan satirlari, alintilar) iceriyor ve management form eksik giderse
    Django POST'u reddeder. Degerleri sayfanin kendisinden okuyunca, bir
    inline eklendiginde ya da cikarildiginda testler kirilmiyor.
    """
    veri = {}

    def ekle(form):
        for ad in form.fields:
            deger = form[ad].value()
            if deger is None:
                continue
            anahtar = form.add_prefix(ad)
            if isinstance(deger, bool):
                # Isaretsiz onay kutusunu tarayici hic gondermez.
                if deger:
                    veri[anahtar] = "on"
            elif isinstance(deger, (list, tuple)):
                veri[anahtar] = [str(v) for v in deger]
            else:
                veri[anahtar] = str(deger)

    ekle(yanit.context["adminform"].form)
    for inline in yanit.context["inline_admin_formsets"]:
        ekle(inline.formset.management_form)
        for form in inline.formset.forms:
            ekle(form)
    return veri
