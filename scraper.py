import json
import os
import re
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

ARCHIVO_JSON = "resultados.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Hora actual de Venezuela (UTC-4)
vzla_tz = timezone(timedelta(hours=-4))
hoy = datetime.now(vzla_tz).strftime("%Y-%m-%d")

if os.path.exists(ARCHIVO_JSON):
    with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
        historial = json.load(f)
else:
    historial = []

def extraer_loteriadehoy():
    url = "https://www.loteriadehoy.com/animalitos/resultados/"
    resp = requests.get(url, headers=HEADERS, timeout=20)
    soup = BeautifulSoup(resp.text, "html.parser")
    texto = soup.get_text("\n", strip=True)
    lineas = [l.strip() for l in texto.split("\n") if l.strip()]

    nuevos = []
    loteria_actual = None

    for i, linea in enumerate(lineas):
        low = linea.lower()
        if "resultados lotto activo" in low or low == "lotto activo":
            loteria_actual = "lotto"
        elif "resultados la granjita" in low or low == "la granjita":
            loteria_actual = "granjita"
        elif "resultados guacharo activo" in low or "guácharo activo" in low:
            loteria_actual = "guacharo"
        elif "resultados " in low and not any(x in low for x in ["lotto activo", "la granjita", "guacharo"]):
            loteria_actual = None

        if loteria_actual:
            # Busca formato "29 Elefante" seguido de hora "08:00 AM"
            m_num = re.match(r"^(00|[0-7]?\d)\s+[A-Za-zÁÉÍÓÚáéíóúñÑ\s]+$", linea)
            if m_num and i + 1 < len(lineas):
                m_hora = re.search(r"(\d{1,2}:\d{2}\s*[AP]M)", lineas[i + 1], re.I)
                if m_hora:
                    nuevos.append({
                        "fecha": hoy,
                        "hora": m_hora.group(1).upper(),
                        "numero": int(m_num.group(1)),
                        "loteria": loteria_actual
                    })
    return nuevos

try:
    resultados_hoy = extraer_loteriadehoy()
    claves = {(r["fecha"], r["loteria"], r.get("hora", "")) for r in historial}
    for item in resultados_hoy:
        clave = (item["fecha"], item["loteria"], item["hora"])
        if clave not in claves:
            historial.append(item)
            claves.add(clave)

    historial = historial[-500:]
    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(historial, f, ensure_ascii=False, indent=2)
    print(f"Extraídos hoy: {len(resultados_hoy)} | Total historial: {len(historial)}")
except Exception as e:
    print("Error:", e)
    
