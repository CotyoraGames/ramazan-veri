import json

from pipeline.build_vakitler import build_file, write_if_valid, write_manifest

ROW = {"tarih": "2026-11-30", "hicri": "21 Cemaziyelahir 1448", "imsak": "06:31", "gunes": "08:01",
       "ogle": "12:58", "ikindi": "15:22", "aksam": "17:44", "yatsi": "19:09"}


def test_build_file_shape():
    assert build_file(9541, [ROW], "2026-12-01T02:00:00Z") == {
        "ilceId": 9541, "guncelleme": "2026-12-01T02:00:00Z", "gunler": [ROW]}


def test_build_file_empty_is_none():
    assert build_file(9541, [], "x") is None


def test_keeps_old_file_on_empty(tmp_path):
    (tmp_path / "9541.json").write_text('{"eski": true}')
    assert write_if_valid(tmp_path, 9541, None) is False
    assert json.loads((tmp_path / "9541.json").read_text()) == {"eski": True}


def test_writes_valid_file(tmp_path):
    data = build_file(9541, [ROW], "t")
    assert write_if_valid(tmp_path, 9541, data) is True
    assert json.loads((tmp_path / "9541.json").read_text(encoding="utf-8")) == data


def test_manifest(tmp_path):
    write_manifest(tmp_path, 970, "2026-12-01T02:00:00Z")
    assert json.loads((tmp_path / "manifest.json").read_text()) == {
        "surum": "2026-12-01T02:00:00Z", "uretim": "2026-12-01T02:00:00Z", "ilceSayisi": 970}


def test_month_done_only_when_no_failures(tmp_path):
    from pipeline.build_vakitler import ay_tamam, kaydet_calisma
    assert ay_tamam(tmp_path, "2027-01") is False
    kaydet_calisma(tmp_path, "2027-01", basarisiz=3)
    assert ay_tamam(tmp_path, "2027-01") is False   # yarım kaldı → ertesi gün yeniden dene
    kaydet_calisma(tmp_path, "2027-01", basarisiz=0)
    assert ay_tamam(tmp_path, "2027-01") is True
    assert ay_tamam(tmp_path, "2027-02") is False
