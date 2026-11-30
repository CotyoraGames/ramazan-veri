"""Bir kerelik: Türkiye'deki Diyanet ilçe ID'lerini data/diyanet_ilceler.json'a yazar.

ezanvakti.emushaf.net'teki ID'ler Diyanet'in kendi ID'leriyle aynıdır (İstanbul = 9541).
Liste repoya commit edilir; bu servise bir daha istek atılmaz.
"""
import json
import time
import urllib.request
from pathlib import Path

BASE = "https://ezanvakti.emushaf.net"
UA = "RamazanDefteri-veri/1.0 (+https://cotyoragames.github.io)"
OUT = Path(__file__).resolve().parent.parent / "data" / "diyanet_ilceler.json"


def _get(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main() -> None:
    sonuc = []
    for sehir in _get("/sehirler/2"):
        time.sleep(1)
        for ilce in _get(f"/ilceler/{sehir['SehirID']}"):
            sonuc.append({
                "sehirId": int(sehir["SehirID"]), "sehirAdi": sehir["SehirAdi"],
                "ilceId": int(ilce["IlceID"]), "ilceAdi": ilce["IlceAdi"],
            })
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(sonuc)} ilçe yazıldı → {OUT}")


if __name__ == "__main__":
    main()
