import zipfile

import pytest

from pipelines import gnaf


def test_wanted_member_puts_each_table_in_its_own_folder():
    assert gnaf.wanted_member("G-NAF/G-NAF NOVEMBER 2026/Standard/NSW_LOCALITY_psv.psv", ["NSW"]) == "LOCALITY/NSW.psv"
    assert gnaf.wanted_member("x/NSW_STREET_LOCALITY_psv.psv", ["NSW"]) == "STREET_LOCALITY/NSW.psv"
    assert (
        gnaf.wanted_member("x/Authority Code/Authority_Code_FLAT_TYPE_AUT_psv.psv", ["NSW"])
        == "AUTHORITY_CODE/FLAT_TYPE.psv"
    )


@pytest.mark.parametrize(
    "name",
    [
        "x/VIC_LOCALITY_psv.psv",  # 選んでいない州
        "x/NSW_ADDRESS_SITE_psv.psv",  # 使わない表
        "x/Authority_Code_ADDRESS_ALIAS_TYPE_AUT_psv.psv",  # 使わないコード
        "x/Extras/GNAF_TableCreation_Scripts/create_tables_ansi.sql",
    ],
)
def test_wanted_member_skips_the_rest(name):
    assert gnaf.wanted_member(name, ["NSW"]) is None


def test_latest_zip_picks_the_newest_gda2020_psv():
    resources = [
        {"url": "https://x/g-naf_aug26_allstates_gda2020_psv_120.zip", "last_modified": "2026-08-20"},
        {"url": "https://x/g-naf_nov26_allstates_gda2020_psv_121.zip", "last_modified": "2026-11-18"},
        {"url": "https://x/g-naf_nov26_allstates_gda94_psv_121.zip", "last_modified": "2026-11-19"},
        {"url": "https://x/g-naf-data-model.pdf", "last_modified": "2026-11-20"},
    ]
    assert gnaf.latest_zip(resources)["url"].endswith("nov26_allstates_gda2020_psv_121.zip")


def test_latest_zip_stops_when_there_is_none():
    with pytest.raises(RuntimeError):
        gnaf.latest_zip([{"url": "https://x/readme.pdf"}])


def psv(columns):
    return "|".join(columns) + "\n"


def test_extract_and_check(tmp_path, monkeypatch):
    monkeypatch.setattr(gnaf, "PSV_DIR", tmp_path / "psv")
    archive = tmp_path / "gnaf.zip"
    with zipfile.ZipFile(archive, "w") as z:
        for table, columns in gnaf.TABLES.items():
            z.writestr(f"G-NAF/Standard/ACT_{table}_psv.psv", psv(columns))
            z.writestr(f"G-NAF/Standard/NSW_{table}_psv.psv", psv(columns))
        for code in gnaf.AUTHORITY_CODES:
            z.writestr(f"G-NAF/Authority Code/Authority_Code_{code}_AUT_psv.psv", psv(["CODE", "NAME", "DESCRIPTION"]))
    written = gnaf.extract(archive, ["ACT"])
    gnaf.check_extracted(written, ["ACT"])
    assert (tmp_path / "psv/LOCALITY/ACT.psv").exists()
    assert not (tmp_path / "psv/LOCALITY/NSW.psv").exists()


def test_check_stops_on_a_missing_column(tmp_path, monkeypatch):
    monkeypatch.setattr(gnaf, "PSV_DIR", tmp_path)
    written = sorted(gnaf.expected_files(["ACT"]))
    for relative in written:
        (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
        table = relative.split("/")[0]
        columns = ["CODE", "NAME"] if table == "AUTHORITY_CODE" else gnaf.TABLES[table]
        (tmp_path / relative).write_text(psv([c for c in columns if c != "POSTCODE"]))
    with pytest.raises(RuntimeError, match="POSTCODE"):
        gnaf.check_extracted(written, ["ACT"])
