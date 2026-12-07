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
    en_etkili = np.argsort(-np.abs(degerler))[:kac_neden]

    nedenler = []
    for j in en_etkili:
        deger = X.iloc[0, j]
        nedenler.append({
            "degisken": SUTUNLAR[j],
            "deger": None if pd.isna(deger) else float(deger),
            "etki": round(float(degerler[j]), 3),
            "yon": "riski artırıyor" if degerler[j] > 0 else "riski azaltıyor",
        })

    return {
        "risk_olasiligi": round(olasilik, 4),
        "karar": "Riskli" if olasilik >= ESIK else "Riskli değil",
        "esik": ESIK,
        "nedenler": nedenler,
    }