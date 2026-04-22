from flask import Flask, render_template, request
from university_utils import merge_universities
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

URL = "https://www.basarisiralamalari.com/bilgisayar-muhendisligi-2024-basari-siralamasi-ve-taban-puanlari/"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def get_cell_text(cell, separator: str = "\n") -> str:
    return separator.join(part.strip() for part in cell.stripped_strings if part.strip())

def fetch_page(url: str) -> requests.Response:
    session = requests.Session()
    session.headers.update(HEADERS)
    return session.get(url, timeout=30)

def scrape_data():
    resp = fetch_page(URL)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    rows = soup.find_all("tr")
    results = []
    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 8:
            continue
        uni_raw = get_cell_text(cols[0])
        bolum_raw = get_cell_text(cols[1])
        if "Devlet" not in uni_raw or "İngilizce" not in bolum_raw:
            continue
        puan_turu = get_cell_text(cols[2], separator=" ")
        yillar = [x.strip() for x in get_cell_text(cols[3]).split("\n") if x.strip()]
        kontenjanlar = [x.strip() for x in get_cell_text(cols[4]).split("\n") if x.strip()]
        yerlesenler = [x.strip() for x in get_cell_text(cols[5]).split("\n") if x.strip()]
        taban_puanlar = [x.strip() for x in get_cell_text(cols[6]).split("\n") if x.strip()]
        basari_siralari = [x.strip() for x in get_cell_text(cols[7]).split("\n") if x.strip()]
        uni_lines = [x.strip() for x in uni_raw.split("\n") if x.strip()]
        bolum_lines = [x.strip() for x in bolum_raw.split("\n") if x.strip()]
        universite = uni_lines[0] if len(uni_lines) > 0 else ""
        fakulte = uni_lines[1] if len(uni_lines) > 1 else ""
        bolum = bolum_lines[0] if len(bolum_lines) > 0 else ""
        import re
        parantez_icerikleri = re.findall(r"\((.*?)\)", uni_raw)
        sehir = ""
        kurum_turu = ""
        for item in parantez_icerikleri:
            temiz = item.strip()
            if temiz in ["Devlet", "Vakıf"]:
                kurum_turu = temiz
            elif temiz:
                sehir = temiz
        veriler = []
        maks = max(len(yillar), len(kontenjanlar), len(yerlesenler), len(taban_puanlar), len(basari_siralari))
        for i in range(maks):
            veriler.append({
                "yil": yillar[i] if i < len(yillar) else "",
                "kontenjan": kontenjanlar[i] if i < len(kontenjanlar) else "",
                "yerlesen": yerlesenler[i] if i < len(yerlesenler) else "",
                "taban_puan": taban_puanlar[i] if i < len(taban_puanlar) else "",
                "basari_sirasi": basari_siralari[i] if i < len(basari_siralari) else ""
            })
        results.append({
            "universite": universite,
            "sehir": sehir,
            "fakulte": fakulte,
            "kurum_turu": kurum_turu,
            "bolum": bolum,
            "dil": "İngilizce",
            "puan_turu": puan_turu,
            "veriler": veriler
        })
    return merge_universities(results)

@app.route("/")
def index():
    data = scrape_data()
    # Şehir listesini oluştur
    sehirler = sorted({row["sehir"] for row in data if row["sehir"]})
    sehir = request.args.get("sehir", "")
    # Sadece şehir filtresi uygula
    filtered = [row for row in data if (not sehir or sehir == row["sehir"])]
    # Şehir ve üniversiteye göre alfabetik sırala
    filtered = sorted(filtered, key=lambda x: (x["sehir"], x["universite"]))
    return render_template("index.html", data=filtered, sehir=sehir, sehirler=sehirler)

if __name__ == "__main__":
    app.run(debug=True)
