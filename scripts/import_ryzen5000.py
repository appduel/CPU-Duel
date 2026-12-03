"""Import the exact approved Ryzen 5000 assets from a single uploaded archive."""
from pathlib import Path
from zipfile import ZipFile
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "ryzen5000-import.zip"
EXPECTED = {
  "assets/sales/ryzen-5000-guide/documento.pdf": "7fbd16bbec4f4cc722c7822c6fa7b67869831a1198c9182a45e286c20b3ecbdf",
  "assets/sales/ryzen-5000-guide/pagina-1.jpg": "d080f34214ae89e58f24d73192a07ebd94aa825c520da8fcc70d444fefcc32e8",
  "assets/sales/ryzen-5000-guide/pagina-2.jpg": "334f0e020af3e7b1058ff37f9a282d1a298ba5388c1ca7e6cc8c176b43719c14",
  "assets/sales/ryzen-5600x-spider/documento.webp": "2934995cf7b4cc62ea7c62ca93c23401f4fd6ba46caa38d8551f3f31e86e5880",
  "assets/sales/ryzen-5800x-spider/documento.webp": "c113f600256df3a6bdc7a8a89b0174b7ded5d09ba50a81b9858cfaae3b1f9dae"
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def run():
    if not ARCHIVE.exists():
        print("No Ryzen 5000 import package; nothing to do.")
        return
    if digest(ARCHIVE.read_bytes()) != "bb50303172f05bc37a049f3ffc339e4274731f543d7c8d16b317b45093f7d614":
        raise ValueError("Unexpected archive SHA256")
    with ZipFile(ARCHIVE) as archive:
        if len(archive.namelist()) != len(EXPECTED) or set(archive.namelist()) != set(EXPECTED):
            raise ValueError("Unexpected archive contents")
        files = {name: archive.read(name) for name in EXPECTED}
    for name, data in files.items():
        if digest(data) != EXPECTED[name]:
            raise ValueError("Invalid asset hash: " + name)
    database = ROOT / "data/cpus.json"
    db = json.loads(database.read_text())
    ids = [c["id"] for c in db["cpus"] if c["series"] == "Ryzen 5000" and c["brand"] == "AMD"]
    specs = [
        ("ryzen-5000-guide", "Ryzen 5000 · guía comercial", ids, "documento.pdf", ["pagina-1.jpg", "pagina-2.jpg"], "20659517-A_la_AMD_Ryzen_5000_Series_HTS.pdf", "Guía histórica de noviembre de 2020; no representa una comparación con procesadores actuales."),
        ("ryzen-5600x-spider", "Ryzen 5 5600X · gráfica competitiva", ["amd-ryzen-5-5600x"], "documento.webp", ["documento.webp"], "20659633-B_la_Ryzen_5_5600X_Competitive_SpiderChart_JPG.webp", "Pruebas de AMD de 2020 frente al Core i5-10600K."),
        ("ryzen-5800x-spider", "Ryzen 7 5800X · gráfica competitiva", ["amd-ryzen-7-5800x"], "documento.webp", ["documento.webp"], "20659631-B_la_Ryzen_7_5800X_Competitive_SpiderChart_JPG.webp", "Pruebas de AMD de 2020. Consulta la nota de cada prueba.")
    ]
    docs = db.setdefault("salesDocuments", [])
    new = []
    for id, title, cpus, original, pages, name, note in specs:
        prefix = "assets/sales/" + id + "/"
        new.append(dict(id=id, title=title, family="Ryzen 5000", kind="Comparativo", date="2020-11" if id=="ryzen-5000-guide" else "2020", language="es-LA", cpus=cpus, note=note, pdf=prefix+original, pages=[prefix+p for p in pages], sha256=EXPECTED[prefix+original], originalName=name))
    for name,data in files.items():
        path=ROOT/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    db["salesDocuments"] = [d for d in docs if d["id"] not in {n["id"] for n in new}] + new
    database.write_text(json.dumps(db,ensure_ascii=False,indent=2)+"\n")
    print("Verified and imported",len(files),"files and",len(new),"sales documents.")

if __name__ == "__main__":
    run()
