import json
import os
import re
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

ARCHIVO_JSON = "resultados.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
vzla_tz = timezone(timedelta(hours=-4))
hoy = datetime.now(vzla_tz).strftime("%Y-%m-%d")

if os.path.exists(ARCHIVO_JSON):
    try:
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
            historial = json.load(f)
    except Exception:
        historial = []
else:
    historial = []

def extraer_resultados():
    url = "https://loteriadehoy.com" + "/animalitos/resultados/"
    resp = requests.get(url, headers=HEADERS, timeout=20)
    soup = BeautifulSoup(resp.text, "html.parser")
    lineas = [l.strip() for l in soup.get_text("\n", strip=True).split("\n") if l.strip()]
    nuevos = []
    loteria_actual = None

    for i, linea in enumerate(lineas):
        low = linea.lower()
        if "lotto activo" in low and "rd" not in low:
            loteria_actual = "lotto"
        elif "la granjita" in low:
            loteria_actual = "granjita"
        elif ("guacharo activo" in low or "guácharo activo" in low) and "guacharito" not in low:
            loteria_actual = "guacharo"
        elif "resultados" in low:
            loteria_actual = None

        if loteria_actual:
            m_num = re.match(r"^(00|[0-7]?\d)\s+[A-Za-zÁÉÍÓÚáéíóúñÑ\s]+$", linea)
            if m_num and i + 1 < len(lineas):
                num_val = int(m_num.group(1))
                if loteria_actual in ["lotto", "granjita"] and num_val > 36:
                    continue
                m_hora = re.search(r"(\d{1,2}:00\s*[AP]M)", lineas[i + 1], re.I)
                if m_hora:
                    nuevos.append({
                        "fecha": hoy,
                        "hora": m_hora.group(1).upper(),
                        "numero": num_val,
                        "loteria": loteria_actual
                    })
    return nuevos

try:
    resultados_hoy = extraer_resultados()
    claves = {(r["fecha"], r["loteria"], r.get("hora", "")) for r in historial}
    for item in resultados_hoy:
        clave = (item["fecha"], item["loteria"], item["hora"])
        if clave not in claves:
            historial.append(item)
            claves.add(clave)
    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(historial[-500:], f, ensure_ascii=False, indent=2)
    print(f"Extraidos hoy: {len(resultados_hoy)} | Total: {len(historial)}")
except Exception as e:
    print("Error:", e)
