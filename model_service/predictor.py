from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

_paket = joblib.load(Path(__file__).parent / "model.pkl")
MODEL = _paket["model"]
ESIK = _paket["esik"]
SUTUNLAR = _paket["sutunlar"]
EXPLAINER = shap.TreeExplainer(MODEL)

# Değeri gönderilmezse 0 sayılacak sütunlar: 0/1 bayraklar ve one-hot sütunları
SIFIR_VARSAYILAN = (
    "FLAG_", "DAYS_EMPLOYED_ANOMALI", "NAME_", "EMERGENCYSTATE_MODE", "HOUSETYPE_MODE",
    "WALLSMATERIAL_MODE", "WEEKDAY_APPR_PROCESS_START", "OCCUPATION_TYPE", "ORGANIZATION_TYPE",
)

# One-hot ile bölünmüş sütunlar, açıklamada tek değişken olarak gösterilir
ONEHOT_GRUPLAR = (
    "NAME_CONTRACT_TYPE", "FLAG_OWN_CAR", "FLAG_OWN_REALTY", "NAME_TYPE_SUITE",
    "NAME_INCOME_TYPE", "NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE",
    "OCCUPATION_TYPE", "WEEKDAY_APPR_PROCESS_START", "ORGANIZATION_TYPE",
    "HOUSETYPE_MODE", "WALLSMATERIAL_MODE", "EMERGENCYSTATE_MODE",
)


def grup_adi(sutun):
    for grup in ONEHOT_GRUPLAR:
        if sutun.startswith(grup + "_"):
            return grup
    return sutun


def tahmin_et(veri: dict, kac_neden: int = 5) -> dict:
    satir = {}
    for sutun in SUTUNLAR:
        if veri.get(sutun) is not None:
            satir[sutun] = veri[sutun]
        elif sutun.startswith(SIFIR_VARSAYILAN):
            satir[sutun] = 0
        else:
            satir[sutun] = np.nan
    X = pd.DataFrame([satir], columns=SUTUNLAR).astype(float)

    olasilik = float(MODEL.predict_proba(X)[0, 1])

    degerler = EXPLAINER(X).values[0]
    if degerler.ndim == 2:
        degerler = degerler[:, 1]
    etkiler = pd.Series(degerler, index=SUTUNLAR).groupby(grup_adi).sum()
    en_etkili = etkiler.abs().sort_values(ascending=False).index[:kac_neden]

    nedenler = []
    for degisken in en_etkili:
        deger = X[degisken].iloc[0] if degisken in X.columns else None
        etki = float(etkiler[degisken])
        nedenler.append({
            "degisken": degisken,
            "deger": None if deger is None or pd.isna(deger) else float(deger),
            "etki": round(etki, 3),
            "yon": "riski artırıyor" if etki > 0 else "riski azaltıyor",
        })

    return {
        "risk_olasiligi": round(olasilik, 4),
        "karar": "Riskli" if olasilik >= ESIK else "Riskli değil",
        "esik": ESIK,
        "nedenler": nedenler,
        "bilinmeyen_alanlar": [k for k in veri if k not in SUTUNLAR],
    }