"""Her Diyanet ilçesi için vakitler/{id}.json ve vakitler/manifest.json üretir.

Ayda bir GitHub Actions'ta çalışır. Diyanet'e nazik davranır: istekler arasında
3 sn bekler, kendini tanıtan bir User-Agent gönderir, art arda hata alırsa durur.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from pipeline.diyanet_parse import parse_yearly_table

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "vakitler"
ILCELER = ROOT / "data" / "diyanet_ilceler.json"
UA = "RamazanDefteri-veri/1.0 (+https://cotyoragames.github.io)"
BEKLEME_SN = 3
ART_ARDA_HATA_SINIRI = 10  # güvenlik duvarına takıldıysak devam etmeyelim
ORNEK_SAYISI = 20  # tam okuma olmayan aylarda kontrol edilen ilçe sayısı


def build_file(ilce_id: int, rows: list[dict], now_iso: str) -> dict | None:
    if not rows:
        return None
    return {"ilceId": ilce_id, "guncelleme": now_iso, "gunler": rows}


def write_if_valid(out_dir: Path, ilce_id: int, data: dict | None) -> bool:
    """Geçerli ve değişmiş veriyi yazar. Boş veri eski dosyaya asla dokunmaz."""
    if data is None:
        return False
    path = out_dir / f"{ilce_id}.json"
    if path.exists():
        try:
            if json.loads(path.read_text(encoding="utf-8")).get("gunler") == data["gunler"]:
                return False  # aynı veri: dosyayı ve manifesti boşuna değiştirme
        except (ValueError, AttributeError):
            pass
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)
    return True


def write_manifest(out_dir: Path, ilce_count: int, now_iso: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"surum": now_iso, "uretim": now_iso, "ilceSayisi": ilce_count}
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")


def ay_tamam(out_dir: Path, ay: str) -> bool:
    """Bu ay için hatasız tamamlanmış bir çalışma var mı? (1-3'ündeki tekrarlar için)"""
    path = out_dir / "son_calisma.json"
    if not path.exists():
        return False
    son = json.loads(path.read_text(encoding="utf-8"))
    return son.get("ay") == ay and son.get("basarisiz") == 0


def kaydet_calisma(out_dir: Path, ay: str, basarisiz: int) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "son_calisma.json").write_text(json.dumps({"ay": ay, "basarisiz": basarisiz}), encoding="utf-8")


def tam_okuma_gerekli(out_dir: Path, ay: int, zorla: bool) -> bool:
    """Diyanet sayfası bütün yılı içerir: tam okuma Ocak'ta (yeni yıl), elle istenince ya da hiç veri yokken."""
    hic_veri_yok = not out_dir.exists() or not any(p.stem.isdigit() for p in out_dir.glob("*.json"))
    return zorla or ay == 1 or hic_veri_yok


def ornek_ilceler(ids: list[int], n: int) -> list[int]:
    """Listeye eşit aralıklarla yayılmış, her ay aynı olan n ilçe."""
    if len(ids) <= n:
        return list(ids)
    return [ids[i * (len(ids) - 1) // (n - 1)] for i in range(n)]


def farkli_mi(out_dir: Path, ilce_id: int, rows: list[dict]) -> bool:
    path = out_dir / f"{ilce_id}.json"
    if not path.exists():
        return True
    return json.loads(path.read_text(encoding="utf-8")).get("gunler") != rows


def fetch_page(ilce_id: int) -> str:
    req = urllib.request.Request(f"https://namazvakitleri.diyanet.gov.tr/tr-TR/{ilce_id}",
                                 headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:  # 301 yönlendirmesini takip eder
        return r.read().decode("utf-8")


def _rows_with_retry(ilce_id: int) -> list[dict]:
    for deneme in range(2):
        try:
            rows = parse_yearly_table(fetch_page(ilce_id))
            if rows:
                return rows
        except Exception as e:  # ağ hatası, zaman aşımı vb.
            print(f"  {ilce_id}: {e}")
        if deneme == 0:
            time.sleep(BEKLEME_SN * 2)
    return []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, help="geliştirme için ilk N ilçe")
    ap.add_argument("--tam", action="store_true", help="ay ne olursa olsun bütün ilçeleri oku")
    args = ap.parse_args()

    ids = [x["ilceId"] for x in json.loads(ILCELER.read_text(encoding="utf-8"))]
    if args.limit:
        ids = ids[: args.limit]
    now = datetime.now(timezone.utc)
    now_iso = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    ay = now.strftime("%Y-%m")
    if not args.limit and ay_tamam(OUT_DIR, ay):
        print(f"{ay} zaten hatasız tamamlandı, atlanıyor.")
        return

    if not args.limit and not tam_okuma_gerekli(OUT_DIR, now.month, args.tam):
        # Hızlı kontrol: birkaç ilçe değişmemişse Diyanet bu yıl düzeltme yapmamış demektir.
        ornek_hata = 0
        for i, ilce_id in enumerate(ornek_ilceler(ids, ORNEK_SAYISI)):
            if i:
                time.sleep(BEKLEME_SN)
            rows = _rows_with_retry(ilce_id)
            if not rows:
                ornek_hata += 1
                continue
            if farkli_mi(OUT_DIR, ilce_id, rows):
                print(f"{ilce_id} değişmiş: tam okumaya geçiliyor.")
                break
        else:
            kaydet_calisma(OUT_DIR, ay, ornek_hata)  # hata varsa ertesi gün yeniden denenir
            print(f"Hızlı kontrol: değişiklik yok (okunamayan: {ornek_hata}).")
            return

    degisen, basarisiz, art_arda, islenen = 0, [], 0, 0
    for i, ilce_id in enumerate(ids):
        islenen += 1
        if i:
            time.sleep(BEKLEME_SN)
        rows = _rows_with_retry(ilce_id)
        if not rows:
            basarisiz.append(ilce_id)
            art_arda += 1
            if art_arda >= ART_ARDA_HATA_SINIRI:
                print("Art arda çok hata: Diyanet engellemiş olabilir, duruluyor.")
                break
            continue
        art_arda = 0
        degisen += write_if_valid(OUT_DIR, ilce_id, build_file(ilce_id, rows, now_iso))

    gecerli = len([p for p in OUT_DIR.glob("*.json") if p.stem.isdigit()]) if OUT_DIR.exists() else 0
    if degisen:
        write_manifest(OUT_DIR, gecerli, now_iso)
    if not args.limit:
        kaydet_calisma(OUT_DIR, ay, len(basarisiz) + (len(ids) - islenen))  # erken durduysa kalanlar da eksik
    print(f"değişen: {degisen}, geçerli dosya: {gecerli}, başarısız: {basarisiz}")


if __name__ == "__main__":
    main()
