"""Cambia solo el titulo del registro de Zenodo 24789632 (supplementary material v1.0.0).
Mismo DOI, sin version nueva. Los demas metadatos (autores, descripcion, etc.) se conservan.
Sin --aplicar solo muestra el titulo actual y el nuevo; no envia nada.

Uso (Mac, en la carpeta del repo del suplemento):
    python3 zenodo_v1_0_0_cambiar_titulo.py             # revisar
    read -s ZENODO_TOKEN; export ZENODO_TOKEN            # pegar el token en ese prompt
    python3 zenodo_v1_0_0_cambiar_titulo.py --aplicar   # publicar
    unset ZENODO_TOKEN
"""
import json, os, sys, urllib.request

DEP = "24789632"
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


# titulo actual del registro publicado (lectura publica, sin token)
with urllib.request.urlopen(f"https://zenodo.org/api/records/{DEP}") as r:
    actual_pub = json.loads(r.read().decode())["metadata"]["title"]
print("Titulo actual :", actual_pub)
print("Titulo nuevo  :", NUEVO)

if not APLICAR:
    print("\n(revision: no se envio nada; use --aplicar)")
    sys.exit(0)
if not TOKEN:
    sys.exit("Falta ZENODO_TOKEN")

call("POST", f"{BASE}/{DEP}/actions/edit")
actual = call("GET", f"{BASE}/{DEP}")["metadata"]
conservar = ["upload_type", "publication_type", "publication_date", "keywords", "language",
             "license", "access_right", "related_identifiers", "version", "creators",
             "description", "contributors", "communities", "grants", "notes", "subjects",
             "dates", "references"]
meta = {k: actual[k] for k in conservar if k in actual}
meta["title"] = NUEVO
call("PUT", f"{BASE}/{DEP}", {"metadata": meta})
res = call("POST", f"{BASE}/{DEP}/actions/publish")
print("Publicado:", res.get("doi"), res.get("links", {}).get("record_html"))
print("Titulo en Zenodo:", res.get("metadata", {}).get("title"))

# deja el .zenodo.json local igual que el registro, para el commit y push
if os.path.exists(".zenodo.json"):
    z = json.load(open(".zenodo.json"))
    z["title"] = NUEVO
    json.dump(z, open(".zenodo.json", "w"), ensure_ascii=False, indent=2)
    open(".zenodo.json", "a").write("\n")
    print(".zenodo.json local actualizado")
