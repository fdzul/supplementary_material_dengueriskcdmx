"""Cambia en la descripcion del registro de Zenodo del suplemento (24789632) el titulo del
articulo ("Risk Map of Dengue Transmission in ...") por el titulo nuevo ("Mapping the Potential
Risk of Dengue Transmission in ..."). Solo cambia la descripcion; mismo DOI, sin version nueva;
los demas metadatos se conservan.
Sin --aplicar solo muestra la frase actual y la nueva; no envia nada.

Uso (Mac):
    python3 zenodo_suplemento_descripcion_titulo_articulo.py             # revisar
    read -s ZENODO_TOKEN; export ZENODO_TOKEN                           # pegar el token en ese prompt
    python3 zenodo_suplemento_descripcion_titulo_articulo.py --aplicar   # publicar
    unset ZENODO_TOKEN
"""
import json, os, re, sys, urllib.request

DEP = "24789632"
VIEJO = "Risk Map of Dengue Transmission in the Metropolitan Area of Mexico City"
NUEVO = "Mapping the Potential Risk of Dengue Transmission in the Metropolitan Area of Mexico City"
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


def descripcion_publica():
    with urllib.request.urlopen(f"https://zenodo.org/api/records/{DEP}") as r:
        return json.loads(r.read().decode())["metadata"]["description"]


def frase(desc):
    m = re.search(r"for the manuscript.*?City(?:</em>)?\.", desc)
    return m.group(0) if m else "(no se encontro la frase)"


actual = descripcion_publica()
nueva = actual.replace(VIEJO, NUEVO)
print(f"Registro {DEP}")
print("  Frase actual :", frase(actual))
print("  Frase nueva  :", frase(nueva))
print("  Apariciones del titulo viejo:", actual.count(VIEJO))

if not APLICAR:
    print("\n(revision: no se envio nada; use --aplicar)")
    sys.exit(0)
if not TOKEN:
    sys.exit("Falta ZENODO_TOKEN")
if actual == nueva:
    sys.exit("La descripcion ya tiene el titulo nuevo; sin cambios")

conservar = ["title", "upload_type", "publication_type", "publication_date", "keywords", "language",
             "license", "access_right", "related_identifiers", "version", "creators",
             "contributors", "communities", "grants", "notes", "subjects", "dates", "references"]
call("POST", f"{BASE}/{DEP}/actions/edit")
dep_meta = call("GET", f"{BASE}/{DEP}")["metadata"]
meta = {k: dep_meta[k] for k in conservar if k in dep_meta}
meta["description"] = dep_meta["description"].replace(VIEJO, NUEVO)
call("PUT", f"{BASE}/{DEP}", {"metadata": meta})
res = call("POST", f"{BASE}/{DEP}/actions/publish")
print("publicado", res.get("doi"))
print("  Frase publicada:", frase(res.get("metadata", {}).get("description", "")))
