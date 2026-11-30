import json

from pipeline.build_vakitler import farkli_mi, ornek_ilceler, tam_okuma_gerekli

ROW = {"tarih": "2026-11-30", "hicri": "21 Cemaziyelahir 1448", "imsak": "06:31", "gunes": "08:01",
       "ogle": "12:58", "ikindi": "15:22", "aksam": "17:44", "yatsi": "19:09"}


def test_full_read_in_january_or_when_forced_or_empty(tmp_path):
    (tmp_path / "9541.json").write_text("{}")
    assert tam_okuma_gerekli(tmp_path, ay=1, zorla=False) is True
    assert tam_okuma_gerekli(tmp_path, ay=6, zorla=True) is True
    assert tam_okuma_gerekli(tmp_path, ay=6, zorla=False) is False
    assert tam_okuma_gerekli(tmp_path / "yok", ay=6, zorla=False) is True  # hiç veri yok


def test_sample_is_spread_and_deterministic():
    ids = list(range(1, 870))
    ornek = ornek_ilceler(ids, 20)
    assert len(ornek) == 20 and len(set(ornek)) == 20
    assert ornek[0] == 1 and ornek[-1] > 800        # listenin başından sonuna yayılmış
    assert ornek == ornek_ilceler(ids, 20)           # her ay aynı ilçeler
    assert ornek_ilceler([5, 6], 20) == [5, 6]


def test_difference_detection(tmp_path):
    (tmp_path / "9541.json").write_text(json.dumps({"ilceId": 9541, "guncelleme": "t", "gunler": [ROW]}))
    assert farkli_mi(tmp_path, 9541, [ROW]) is False
    assert farkli_mi(tmp_path, 9541, [{**ROW, "ikindi": "15:23"}]) is True
    assert farkli_mi(tmp_path, 1, [ROW]) is True     # dosya yoksa fark var say
