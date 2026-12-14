#!/usr/bin/env python3
"""Actualiza el registro de Zenodo 24789632 (suplemento v1.0.0): los nueve autores
como creadores y la descripcion ampliada. Sin --aplicar solo muestra lo que enviaria.

Uso (Mac), desde la carpeta del repositorio del suplemento:
    read -s ZENODO_TOKEN; export ZENODO_TOKEN
    python3 zenodo_v1_0_0_autores_y_descripcion.py            # revisar
    python3 zenodo_v1_0_0_autores_y_descripcion.py --aplicar  # publicar
Token: zenodo.org/account/settings/applications (scopes deposit:write y deposit:actions).
"""
import json, os, sys, urllib.request

DEP = "24789632"
BASE = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "")
APLICAR = "--aplicar" in sys.argv

DESC = """<p>Extended methods and supplementary results for the manuscript <em>Risk Map of Dengue Transmission in the Metropolitan Area of Mexico City</em>.</p>
<ul>
<li><strong>Part A.</strong> Extended methods.</li>
<li><strong>Part B.</strong> Results of the <em>Aedes aegypti</em> (ovitrap) model.</li>
<li><strong>Part C.</strong> Results of the imported dengue cases model.</li>
<li><strong>Part D.</strong> Results of the risk map.</li>
</ul>
<p><strong>How to use this record.</strong></p>
<ol>
<li><strong>Read it online (interactive):</strong> <a href="https://prismatic-kataifi-a74e82.netlify.app/supplementary_material.html">https://prismatic-kataifi-a74e82.netlify.app/supplementary_material.html</a></li>
<li><strong>Download it:</strong> the zip of this record contains the Quarto source (<code>supplementary_material.qmd</code>), the rendered HTML (self-contained; it opens in any web browser without an internet connection, except for the basemap of Figure S1), the PDF and Word versions, and the figures used by the document. The interactive maps (Figures S18, S25 and S26) are displayed only in the HTML version.</li>
<li><strong>Source repository:</strong> <a href="https://github.com/fdzul/supplementary_material_dengueriskcdmx">https://github.com/fdzul/supplementary_material_dengueriskcdmx</a></li>
</ol>
<p><strong>Related software.</strong></p>
<ul>
<li>R package <em>dengueriskcdmx</em>: <a href="https://github.com/fdzul/dengueriskcdmx">GitHub</a>, <a href="https://fdzul.github.io/dengueriskcdmx/">documentation</a>, DOI <a href="https://doi.org/10.5281/zenodo.24739599">10.5281/zenodo.24739599</a>.</li>
<li>Python package <em>dengueriskcdmx</em>: <a href="https://github.com/fdzul/dengueriskcdmx-py">GitHub</a>, <a href="https://fdzul.github.io/dengueriskcdmx-py/">documentation</a>, <a href="https://pypi.org/project/dengueriskcdmx/">PyPI</a>, DOI <a href="https://doi.org/10.5281/zenodo.24739601">10.5281/zenodo.24739601</a>.</li>
<li>Interactive dashboard: <a href="https://eclectic-alfajores-088839.netlify.app">https://eclectic-alfajores-088839.netlify.app</a>, DOI <a href="https://doi.org/10.5281/zenodo.24753236">10.5281/zenodo.24753236</a>.</li>
</ul>
<p><strong>Data availability.</strong> Confirmed dengue case data are not distributed.</p>
<p><strong>License.</strong> CC-BY-4.0.</p>"""

def call(metodo, url, cuerpo=None):
    req = urllib.request.Request(url, method=metodo,
        data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        t = r.read().decode()
        return json.loads(t) if t else {}

z = json.load(open(".zenodo.json"))
creadores = [{k: v for k, v in c.items() if k != "type"} for c in z["creators"] + z.get("contributors", [])]
vistos, unicos = set(), []
for c in creadores:
    if c["name"] not in vistos:
        vistos.add(c["name"]); unicos.append(c)
print("Creadores a enviar:")
for i, c in enumerate(unicos, 1):
    print(f"  {i}. {c['name']} | {c.get('orcid','sin ORCID')}")

if not APLICAR:
    print("\n(revision: no se envio nada; use --aplicar)")
    sys.exit(0)
if not TOKEN:
    sys.exit("Falta ZENODO_TOKEN")

call("POST", f"{BASE}/{DEP}/actions/edit")
actual = call("GET", f"{BASE}/{DEP}")["metadata"]
permitidas = ["upload_type", "publication_type", "title", "publication_date", "keywords",
              "language", "license", "access_right", "related_identifiers", "version"]
meta = {k: actual[k] for k in permitidas if k in actual}
meta["creators"] = unicos
meta["description"] = DESC
call("PUT", f"{BASE}/{DEP}", {"metadata": meta})
res = call("POST", f"{BASE}/{DEP}/actions/publish")
print("Publicado:", res.get("doi"), res.get("links", {}).get("record_html"))

# deja el .zenodo.json local igual que el registro, para el commit y push
z["creators"] = unicos
z.pop("contributors", None)
z["description"] = DESC
json.dump(z, open(".zenodo.json", "w"), ensure_ascii=False, indent=2)
open(".zenodo.json", "a").write("\n")
print(".zenodo.json local actualizado")
