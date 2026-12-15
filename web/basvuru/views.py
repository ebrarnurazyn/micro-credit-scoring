import requests
from django.conf import settings
from django.shortcuts import render

from .forms import BasvuruFormu

TURKCE_ADLAR = {
    "EXT_SOURCE_1": "Dış kaynak skoru 1",
    "EXT_SOURCE_2": "Dış kaynak skoru 2",
    "EXT_SOURCE_3": "Dış kaynak skoru 3",
    "AMT_INCOME_TOTAL": "Yıllık gelir",
    "AMT_CREDIT": "Kredi tutarı",
    "AMT_GOODS_PRICE": "Mal fiyatı",
    "AMT_ANNUITY": "Taksit tutarı",
    "DAYS_BIRTH": "Yaş",
    "DAYS_EMPLOYED": "Çalışma süresi",
    "DAYS_REGISTRATION": "Kayıt değişikliği",
    "DAYS_ID_PUBLISH": "Kimlik yenileme",
    "DAYS_LAST_PHONE_CHANGE": "Telefon değişikliği",
    "REGION_RATING_CLIENT": "Bölge puanı",
    "NAME_EDUCATION_TYPE": "Eğitim",
    "NAME_FAMILY_STATUS": "Medeni durum",
    "NAME_CONTRACT_TYPE": "Kredi türü",
    "FLAG_OWN_CAR": "Araba sahipliği",
    "FLAG_OWN_REALTY": "Ev sahipliği",
    "OCCUPATION_TYPE": "Meslek",
    "ORGANIZATION_TYPE": "Çalıştığı sektör",
}


def turkce_ad(degisken):
    for ad, turkce in TURKCE_ADLAR.items():
        if degisken.startswith(ad):
            return turkce
    return degisken


def formu_modele_cevir(v):
    veri = {
        "AMT_INCOME_TOTAL": v["gelir"],
        "AMT_CREDIT": v["kredi_tutari"],
        "AMT_GOODS_PRICE": v["mal_fiyati"],
        "AMT_ANNUITY": v["taksit"],
        "DAYS_BIRTH": -v["yas"] * 365,
        "DAYS_EMPLOYED": -v["calisma_yili"] * 365,
        "DAYS_REGISTRATION": -v["kayit_yili"] * 365,
        "DAYS_ID_PUBLISH": -v["kimlik_yili"] * 365,
        "REGION_RATING_CLIENT": int(v["bolge_puani"]),
        "REGION_RATING_CLIENT_W_CITY": int(v["bolge_puani"]),
        "EXT_SOURCE_1": v["ext_source_1"],
        "EXT_SOURCE_2": v["ext_source_2"],
        "EXT_SOURCE_3": v["ext_source_3"],
        f"NAME_CONTRACT_TYPE_{v['kredi_turu']}": 1,
        f"NAME_EDUCATION_TYPE_{v['egitim']}": 1,
        f"NAME_FAMILY_STATUS_{v['medeni_durum']}": 1,
        f"FLAG_OWN_CAR_{v['araba']}": 1,
        f"FLAG_OWN_REALTY_{v['ev']}": 1,
    }
    return veri


def basvuru_formu(request):
    sonuc = None
    hata = None

    if request.method == "POST":
        form = BasvuruFormu(request.POST)
        if form.is_valid():
            veri = formu_modele_cevir(form.cleaned_data)
            try:
                cevap = requests.post(f"{settings.MODEL_SERVIS_URL}/tahmin",
                                      json={"veri": veri}, timeout=10)
                cevap.raise_for_status()
                sonuc = cevap.json()
                sonuc["risk_yuzde"] = round(sonuc["risk_olasiligi"] * 100, 1)
                for neden in sonuc["nedenler"]:
                    neden["ad"] = turkce_ad(neden["degisken"])
            except requests.RequestException:
                hata = "Model servisine ulaşılamadı. Model servisi çalışıyor mu?"
    else:
        form = BasvuruFormu()

    return render(request, "basvuru/form.html", {"form": form, "sonuc": sonuc, "hata": hata})