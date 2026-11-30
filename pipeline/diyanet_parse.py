"""Diyanet namaz vakti sayfasındaki yıllık tabloyu ayrıştırır."""
from __future__ import annotations

import html
from html.parser import HTMLParser

from pipeline.turkce import AYLAR, kucuk_harf

ALANLAR = ("tarih", "hicri", "imsak", "gunes", "ogle", "ikindi", "aksam", "yatsi")


def parse_turkish_date(text: str) -> str:
    """'02 Aralık 2026 Çarşamba' → '2026-12-02'. Gün adı yok sayılır."""
    gun, ay, yil = html.unescape(text).split()[:3]
    return f"{int(yil):04d}-{AYLAR[kucuk_harf(ay)]:02d}-{int(gun):02d}"


class _YillikTablo(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tablo_derinligi = 0  # yıllık tablonun içindeyken > 0
        self.satirlar: list[list[str]] = []
        self.satir: list[str] | None = None
        self.hucre: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            if self.tablo_derinligi:
                self.tablo_derinligi += 1
            elif dict(attrs).get("aria-describedby") == "table-caption-yearly":
                self.tablo_derinligi = 1
        elif not self.tablo_derinligi:
            return
        elif tag == "tr":
            self.satir = []
        elif tag == "td" and self.satir is not None:
            self.hucre = []

    def handle_endtag(self, tag):
        if not self.tablo_derinligi:
            return
        if tag == "table":
            self.tablo_derinligi -= 1
        elif tag == "td" and self.hucre is not None and self.satir is not None:
            self.satir.append(" ".join("".join(self.hucre).split()))
            self.hucre = None
        elif tag == "tr" and self.satir is not None:
            self.satirlar.append(self.satir)
            self.satir = None

    def handle_data(self, data):
        if self.hucre is not None:
            self.hucre.append(data)


def parse_yearly_table(page: str) -> list[dict]:
    """Yıllık tablodaki her günü sözlük olarak döndürür. Tablo yoksa []."""
    p = _YillikTablo()
    p.feed(page)
    gunler = {}
    for hucreler in p.satirlar:
        if len(hucreler) != len(ALANLAR):
            continue
        satir = dict(zip(ALANLAR, hucreler))
        satir["tarih"] = parse_turkish_date(satir["tarih"])
        gunler[satir["tarih"]] = satir
    return [gunler[t] for t in sorted(gunler)]
