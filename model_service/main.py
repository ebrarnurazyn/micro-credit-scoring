from fastapi import FastAPI
from pydantic import BaseModel

from predictor import ESIK, SUTUNLAR, tahmin_et

app = FastAPI(title="Mikro-Kredi Skorlama - Model Servisi")


class Basvuru(BaseModel):
    veri: dict[str, float | None]


@app.get("/saglik")
def saglik():
    return {"durum": "çalışıyor", "sutun_sayisi": len(SUTUNLAR), "esik": ESIK}


@app.post("/tahmin")
def tahmin(basvuru: Basvuru):
    return tahmin_et(basvuru.veri)