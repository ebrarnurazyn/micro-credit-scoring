from django import forms

EGITIM = [
    ("Secondary___secondary_special", "Lise / meslek lisesi"),
    ("Higher_education", "Üniversite"),
    ("Incomplete_higher", "Üniversite (yarım)"),
    ("Lower_secondary", "Ortaokul"),
    ("Academic_degree", "Yüksek lisans / doktora"),
]

MEDENI_DURUM = [
    ("Married", "Evli"),
    ("Single___not_married", "Bekar"),
    ("Civil_marriage", "Resmi olmayan birliktelik"),
    ("Separated", "Ayrı yaşıyor / boşanmış"),
    ("Widow", "Dul"),
]

KREDI_TURU = [
    ("Cash_loans", "Nakit kredi"),
    ("Revolving_loans", "Kredi kartı / döner kredi"),
]

EVET_HAYIR = [("Y", "Evet"), ("N", "Hayır")]


class BasvuruFormu(forms.Form):
    gelir = forms.FloatField(label="Yıllık gelir", min_value=0)
    kredi_tutari = forms.FloatField(label="İstenen kredi tutarı", min_value=0)
    mal_fiyati = forms.FloatField(label="Alınacak malın fiyatı", min_value=0)
    taksit = forms.FloatField(label="Taksit tutarı", min_value=0)
    kredi_turu = forms.ChoiceField(label="Kredi türü", choices=KREDI_TURU)

    yas = forms.IntegerField(label="Yaş", min_value=18, max_value=100)
    calisma_yili = forms.FloatField(label="Şu anki işinde kaç yıldır çalışıyor", min_value=0)
    kayit_yili = forms.FloatField(label="Kayıt bilgilerini kaç yıl önce değiştirdi", min_value=0)
    kimlik_yili = forms.FloatField(label="Kimliğini kaç yıl önce yeniledi", min_value=0)
    egitim = forms.ChoiceField(label="Eğitim", choices=EGITIM)
    medeni_durum = forms.ChoiceField(label="Medeni durum", choices=MEDENI_DURUM)
    araba = forms.ChoiceField(label="Arabası var mı", choices=EVET_HAYIR)
    ev = forms.ChoiceField(label="Evi var mı", choices=EVET_HAYIR)
    bolge_puani = forms.ChoiceField(label="Yaşadığı bölgenin puanı (1 en iyi)",
                                    choices=[(1, "1"), (2, "2"), (3, "3")])

    ext_source_1 = forms.FloatField(label="Dış kaynak skoru 1 (0–1)", min_value=0, max_value=1, required=False)
    ext_source_2 = forms.FloatField(label="Dış kaynak skoru 2 (0–1)", min_value=0, max_value=1)
    ext_source_3 = forms.FloatField(label="Dış kaynak skoru 3 (0–1)", min_value=0, max_value=1)