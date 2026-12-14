"""Cambia solo el titulo de los registros de Zenodo del paquete R (24739600), del paquete
Python (24739602) y del dashboard (24753237) al titulo del manuscrito, conservando el nombre del paquete al inicio. Mismo DOI, sin version nueva. Los demas
metadatos (autores, descripcion, etc.) se conservan.
Sin --aplicar solo muestra el titulo actual y el nuevo; no envia nada.

Uso (Mac, en la carpeta del repo del suplemento):
    python3 zenodo_titulo_paquetes_r_python.py             # revisar
    read -s ZENODO_TOKEN; export ZENODO_TOKEN              # pegar el token en ese prompt
    python3 zenodo_titulo_paquetes_r_python.py --aplicar   # publicar
    unset ZENODO_TOKEN
"""
import json, os, sys, urllib.request

COLA = "Mapping the Potential Risk of Dengue Transmission in the Metropolitan Area of Mexico City"
# etiqueta: (registro, titulo nuevo); conservan el nombre del paquete al inicio
REGISTROS = {
    "paquete R dengueriskcdmx 0.1.0": ("24739600", f"dengueriskcdmx: Data, Rasters and Code for {COLA}"),
    "paquete Python": ("24739602", f"dengueriskcdmx (Python): Data and Rasters for {COLA}"),
    "dashboard ae_aegypti_cdmx v1.0.0": ("24753237", f"Interactive Dashboard for {COLA}"),
}
BASE = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "")
APLICAR = "--aplicar" in sys.argv


def call(metodo, url, cuerpo=None):
    req = urllib.request.Request(url, method=metodo,
        data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        t = r.read().decode()
        return json.loads(t) if t else {}


def titulo_publico(dep):
    with urllib.request.urlopen(f"https://zenodo.org/api/records/{dep}") as r:
        return json.loads(r.read().decode())["metadata"]["title"]


for etiqueta, (dep, nuevo) in REGISTROS.items():
    print(f"\n{etiqueta} (registro {dep})")
    print("  Titulo actual :", titulo_publico(dep))
    print("  Titulo nuevo  :", nuevo)

if not APLICAR:
    print("\n(revision: no se envio nada; use --aplicar)")
    sys.exit(0)
if not TOKEN:
    sys.exit("Falta ZENODO_TOKEN")

conservar = ["upload_type", "publication_type", "publication_date", "keywords", "language",
             "license", "access_right", "related_identifiers", "version", "creators",
             "description", "contributors", "communities", "grants", "notes", "subjects",
             "dates", "references"]
for etiqueta, (dep, nuevo) in REGISTROS.items():
    if titulo_publico(dep) == nuevo:
        print(f"{etiqueta}: ya tenia el titulo nuevo, sin cambios")
        continue
    call("POST", f"{BASE}/{dep}/actions/edit")
    actual = call("GET", f"{BASE}/{dep}")["metadata"]
    meta = {k: actual[k] for k in conservar if k in actual}
    meta["title"] = nuevo
    call("PUT", f"{BASE}/{dep}", {"metadata": meta})
    res = call("POST", f"{BASE}/{dep}/actions/publish")
    print(f"{etiqueta}: publicado {res.get('doi')} -> {res.get('metadata', {}).get('title')}")
