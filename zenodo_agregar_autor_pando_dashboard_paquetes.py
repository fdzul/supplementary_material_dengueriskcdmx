"""Agrega a la Dra. Victoria Pando-Robles como ultima autora en los registros de Zenodo del
dashboard (ae_aegypti_cdmx v1.0.0), el paquete de R (dengueriskcdmx 0.1.0) y el paquete de
Python. Mismo DOI, sin version nueva. Los demas metadatos se conservan.
Sin --aplicar solo muestra los autores actuales y como quedarian; no envia nada.

Uso (Mac):
    python3 zenodo_agregar_autor_pando_dashboard_paquetes.py            # revisar
    read -s ZENODO_TOKEN; export ZENODO_TOKEN                            # pegar token en ese prompt
    python3 zenodo_agregar_autor_pando_dashboard_paquetes.py --aplicar  # publicar
    unset ZENODO_TOKEN
"""
import json, os, sys, urllib.request

# registro de la version vigente de cada software (el DOI de concepto sigue a la ultima version)
REGISTROS = {
    "dashboard ae_aegypti_cdmx v1.0.0": "24753237",
    "paquete R dengueriskcdmx 0.1.0": "24739600",
    "paquete Python": "24739602",
}
AUTORA = {"name": "Pando-Robles, Victoria",   # misma entrada que en el .zenodo.json del suplemento (sin ORCID)
          "affiliation": "Centro de Investigación sobre Enfermedades Infecciosas, Instituto Nacional de Salud Pública, Cuernavaca, Morelos, México"}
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


def publico(dep):
    with urllib.request.urlopen(f"https://zenodo.org/api/records/{dep}") as r:
        return json.loads(r.read().decode())["metadata"]


def ya_esta(creators):
    return any("pando" in c.get("name", "").lower() for c in creators)


for etiqueta, dep in REGISTROS.items():
    m = publico(dep)
    print(f"\n{etiqueta} (registro {dep}): {m['title']}")
    for i, c in enumerate(m["creators"], 1):
        print(f"  {i}. {c['name']}")
    print("  -> se agregaria al final:" if not ya_esta(m["creators"]) else "  -> ya esta; no se toca:",
          AUTORA["name"], "|", AUTORA["affiliation"])

if not APLICAR:
    print("\n(revision: no se envio nada; use --aplicar)")
    sys.exit(0)
if not TOKEN:
    sys.exit("Falta ZENODO_TOKEN")

conservar = ["upload_type", "publication_type", "title", "publication_date", "keywords", "language",
             "license", "access_right", "related_identifiers", "version", "creators",
             "description", "contributors", "communities", "grants", "notes", "subjects",
             "dates", "references"]
for etiqueta, dep in REGISTROS.items():
    if ya_esta(publico(dep)["creators"]):
        print(f"{etiqueta}: ya incluia a la autora, sin cambios")
        continue
    call("POST", f"{BASE}/{dep}/actions/edit")
    actual = call("GET", f"{BASE}/{dep}")["metadata"]
    meta = {k: actual[k] for k in conservar if k in actual}
    meta["creators"] = list(actual["creators"]) + [AUTORA]
    call("PUT", f"{BASE}/{dep}", {"metadata": meta})
    res = call("POST", f"{BASE}/{dep}/actions/publish")
    print(f"{etiqueta}: publicado {res.get('doi')} ->",
          [c["name"] for c in res.get("metadata", {}).get("creators", [])][-2:])
