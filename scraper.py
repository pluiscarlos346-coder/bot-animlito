import json
import os
import re
from datetime import datetime
import requests
from bs4 import BeautifulSoup

ARCHIVO_JSON = "resultados.json"
HEADERS = {"User-Agent": "Mozilla/5.0"}

if os.path.exists(ARCHIVO_JSON):
    with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
        historial = json.load(f)
else:
    historial = []

def extraer_tuazar():
    url = "https://tuazar.com"
    resp = requests.get(url, headers=HEADERS, timeout=15)
    soup = BeautifulSoup(resp.text, "html.parser")
    hoy = datetime.now().strftime("%Y-%m-%d")
    nuevos = []

    bloques = soup.find_all(["div", "section"])
    loteria_actual = None

    for bloque in bloques:
        texto = bloque.get_text(" ", strip=True).lower()
        if "lotto activo" in texto and len(texto) < 60:
            loteria_actual = "lotto"
        elif "la granjita" in texto and len(texto) < 60:
            loteria_actual = "granjita"
        elif "guacharo" in texto and len(texto) < 60:
            loteria_actual = "guacharo"

        if loteria_actual:
            coincidencias = re.findall(r"(\d{1,2}:\d{2}\s*[ap]m).*?(\b00\b|\b[0-7]?\d\b)", texto)
            for hora, num in coincidencias:
                nuevos.append({
                    "fecha": hoy,
                    "hora": hora.upper(),
                    "numero": int(num),
                    "loteria": loteria_actual
                })
    return nuevos

try:
    resultados_hoy = extraer_tuazar()
    claves = {(r["fecha"], r["loteria"], r.get("hora", "")) for r in historial}
    for item in resultados_hoy:
        clave = (item["fecha"], item["loteria"], item["hora"])
        if clave not in claves:
            historial.append(item)
            claves.add(clave)

    historial = historial[-400:]
    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(historial, f, ensure_ascii=False, indent=2)
    print(f"OK. Total registros: {len(historial)}")
except Exception as e:
    print("Error:", e)
