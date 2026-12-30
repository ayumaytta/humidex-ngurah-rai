import csv
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

LAT = -8.7482
LON = 115.1672
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def hitung_dew_point_c(temp_c: float, rh: float) -> float:
    a, b = 17.27, 237.7
    rh_clamped = max(1.0, min(100.0, rh))
    gamma = (a * temp_c) / (b + temp_c) + math.log(rh_clamped / 100.0)
    return (b * gamma) / (a - gamma)


def hitung_humidex(temp_c: float, rh: float) -> float:
    td = hitung_dew_point_c(temp_c, rh)
    e = 6.11 * math.exp(5417.7530 * ((1 / 273.16) - (1 / (273.15 + td))))
    return temp_c + (5 / 9) * (e - 10)


def kategori_humidex(h: float) -> dict:
    # Skala rujukan umum Environment Canada
    if h < 30:
        return {"label": "Nyaman", "level": "safe", "saran": "Kondisi relatif nyaman untuk aktivitas luar ruang."}
    if h < 40:
        return {"label": "Sedikit Tidak Nyaman", "level": "mild", "saran": "Cukup hidrasi dan manfaatkan area teduh."}
    if h < 46:
        return {"label": "Tidak Nyaman", "level": "moderate", "saran": "Batasi aktivitas fisik berat di siang hari."}
    if h < 54:
        return {"label": "Sangat Tidak Nyaman", "level": "high", "saran": "Risiko kelelahan panas; perbanyak istirahat di ruang berpendingin."}
    return {"label": "Sangat Berbahaya", "level": "extreme", "saran": "Waspada risiko heat stroke; hindari paparan langsung."}


def ambil_data_open_meteo(forecast_days: int = 3) -> list[dict]:
    params = urllib.parse.urlencode({
        "latitude": LAT,
        "longitude": LON,
        "models": "ecmwf_ifs025_ensemble_mean",
        "daily": "temperature_2m_mean,relative_humidity_2m_mean",
        "forecast_days": forecast_days,
        "timezone": "Asia/Makassar",
    })
    url = f"https://ensemble-api.open-meteo.com/v1/ensemble?{params}"
    with urllib.request.urlopen(url, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    daily = payload["daily"]
    rows = []
    for i, tanggal in enumerate(daily["time"]):
        temp = float(daily["temperature_2m_mean"][i])
        rh = float(daily["relative_humidity_2m_mean"][i])
        dew_point = hitung_dew_point_c(temp, rh)
        humidex = hitung_humidex(temp, rh)
        info = kategori_humidex(humidex)
        rows.append({
            "tanggal": tanggal,
            "temp_c": round(temp, 1),
            "rh_pct": round(rh, 1),
            "dew_point_c": round(dew_point, 1),
            "humidex": round(humidex, 1),
            "kategori": info["label"],
            "level": info["level"],
            "saran": info["saran"],
        })
    return rows


def simpan_output(rows: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    json_path = DATA_DIR / "humidex_3days.json"
    csv_path = DATA_DIR / "humidex_3days.csv"

    output = {
        "lokasi": "Bandara Internasional I Gusti Ngurah Rai, Bali",
        "koordinat": {"lat": LAT, "lon": LON},
        "model": "ecmwf_ifs025_ensemble_mean",
        "data": rows,
    }
    json_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    data_3_hari = ambil_data_open_meteo(forecast_days=3)
    simpan_output(data_3_hari)
    print(json.dumps(data_3_hari, indent=2, ensure_ascii=False))