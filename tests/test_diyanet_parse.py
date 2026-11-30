from pathlib import Path

from pipeline.diyanet_parse import parse_turkish_date, parse_yearly_table

FIX = Path(__file__).parent / "fixtures"


def test_parse_turkish_date():
    assert parse_turkish_date("02 Aralık 2026 &#199;arşamba") == "2026-12-02"
    assert parse_turkish_date("30 Kasım 2026 Pazartesi") == "2026-11-30"
    assert parse_turkish_date("01 Ocak 2027 Cuma") == "2027-01-01"


def test_yearly_table_istanbul():
    rows = parse_yearly_table((FIX / "istanbul_9541.html").read_text(encoding="utf-8"))
    by_date = {r["tarih"]: r for r in rows}
    assert by_date["2026-11-30"] == {
        "tarih": "2026-11-30", "hicri": "21 Cemaziyelahir 1448",
        "imsak": "06:31", "gunes": "08:01", "ogle": "12:58",
        "ikindi": "15:22", "aksam": "17:44", "yatsi": "19:09",
    }
    assert by_date["2026-12-31"]["yatsi"] == "19:18"
    assert len(rows) == len(by_date)  # tekrar eden gün yok
    assert [r["tarih"] for r in rows] == sorted(by_date)


def test_waf_page_returns_empty():
    assert parse_yearly_table((FIX / "waf.html").read_text(encoding="utf-8")) == []
