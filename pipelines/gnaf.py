"""G-NAF（Geocoded National Address File、オーストラリアの全住所）を取り込む。

配布物は data.gov.au の CKAN にある、全州の PSV（| 区切り）をまとめた zip（GDA2020 版、約 1.7GB）。
住所をメッシュブロックから SA1 につなぐため、ABS のメッシュブロック割当表（xlsx）も取る。

1. CKAN の API から G-NAF の配布物を引き、GDA2020 の PSV の zip を取る
2. zip から使う表（TABLES と AUTHORITY_CODES）の PSV だけを data/gnaf/psv/<表>/ に出し、zip は消す
3. ABS のメッシュブロック割当表を data/gnaf/MB_2021_AUST.xlsx に取る
4. 取得の記録を data/gnaf/source_file.ndjson に書く

出力: data/gnaf/psv/<表>/<州>.psv、data/gnaf/psv/AUTHORITY_CODE/<表>.psv、data/gnaf/MB_2021_AUST.xlsx、data/gnaf/source_file.ndjson

データソース:
- G-NAF（Geoscape Australia、Open G-NAF End User Licence Agreement）
  https://data.gov.au/data/dataset/geocoded-national-address-file-g-naf
- ASGS Edition 3 Mesh Block allocation file（Australian Bureau of Statistics、CC BY 4.0）
"""

import json
import logging
import os
import re
import shutil
import zipfile
from pathlib import Path

from shared.fetch import fetch, fetch_file, write_atomic

logger = logging.getLogger("pipelines")

PACKAGE_URL = "https://data.gov.au/data/api/3/action/package_show?id=geocoded-national-address-file-g-naf"
MB_ALLOCATION_URL = (
    "https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs/"
    "edition-3-july-2021-june-2026/access-and-downloads/allocation-files/MB_2021_AUST.xlsx"
)
# data.gov.au の API は dataset-data-gov-au が毎週読めている名乗りに合わせる
USER_AGENT = "queria-build (+https://queria.io)"
OUT = Path("data/gnaf")
PSV_DIR = OUT / "psv"
SOURCE_FILES = OUT / "source_file.ndjson"
STATES = ["ACT", "NSW", "NT", "OT", "QLD", "SA", "TAS", "VIC", "WA"]

# 州ごとの表と、その中で使う列。列が無くなっていたら止める
TABLES = {
    "ADDRESS_DETAIL": [
        "ADDRESS_DETAIL_PID", "DATE_CREATED", "DATE_LAST_MODIFIED", "DATE_RETIRED", "BUILDING_NAME",
        "LOT_NUMBER_PREFIX", "LOT_NUMBER", "LOT_NUMBER_SUFFIX",
        "FLAT_TYPE_CODE", "FLAT_NUMBER_PREFIX", "FLAT_NUMBER", "FLAT_NUMBER_SUFFIX",
        "LEVEL_TYPE_CODE", "LEVEL_NUMBER_PREFIX", "LEVEL_NUMBER", "LEVEL_NUMBER_SUFFIX",
        "NUMBER_FIRST_PREFIX", "NUMBER_FIRST", "NUMBER_FIRST_SUFFIX",
        "NUMBER_LAST_PREFIX", "NUMBER_LAST", "NUMBER_LAST_SUFFIX",
        "STREET_LOCALITY_PID", "LOCALITY_PID", "ALIAS_PRINCIPAL", "POSTCODE", "LEGAL_PARCEL_ID",
        "CONFIDENCE", "PRIMARY_SECONDARY",
    ],
    "ADDRESS_DEFAULT_GEOCODE": ["ADDRESS_DETAIL_PID", "DATE_RETIRED", "GEOCODE_TYPE_CODE", "LONGITUDE", "LATITUDE"],
    "ADDRESS_MESH_BLOCK_2021": ["ADDRESS_DETAIL_PID", "DATE_RETIRED", "MB_MATCH_CODE", "MB_2021_PID"],
    "MB_2021": ["MB_2021_PID", "DATE_RETIRED", "MB_2021_CODE"],
    "LOCALITY": ["LOCALITY_PID", "DATE_RETIRED", "LOCALITY_NAME", "STATE_PID"],
    "STREET_LOCALITY": ["STREET_LOCALITY_PID", "DATE_RETIRED", "STREET_NAME", "STREET_TYPE_CODE", "STREET_SUFFIX_CODE"],
    "STATE": ["STATE_PID", "DATE_RETIRED", "STATE_NAME", "STATE_ABBREVIATION"],
}
# コードの名前の表（全国で 1 つ）
AUTHORITY_CODES = ["FLAT_TYPE", "LEVEL_TYPE", "STREET_TYPE", "STREET_SUFFIX", "GEOCODE_TYPE", "MB_MATCH_CODE"]


def states() -> list[str]:
    """GNAF_STATES（カンマ区切りの州の略号）があればそれだけにする。PR のビルド確認で使う。"""
    wanted = os.environ.get("GNAF_STATES")
    return wanted.split(",") if wanted else STATES


def is_psv_zip(resource: dict) -> bool:
    url = resource["url"].lower()
    return url.endswith(".zip") and "gda2020" in url and "psv" in url


def latest_zip(resources: list[dict]) -> dict:
    """GDA2020 の PSV の zip のうち、最も新しいもの。"""
    candidates = [r for r in resources if is_psv_zip(r)]
    if not candidates:
        raise RuntimeError("G-NAF の GDA2020 PSV の zip が見つからない")
    return max(candidates, key=lambda r: r.get("last_modified") or r.get("created") or "")


def wanted_member(name: str, state_codes: list[str]) -> str | None:
    """zip の中のファイルのうち、出すものなら出す先（PSV_DIR からの相対パス）を返す。

    州ごとの表は <表>/<州>.psv、コードの名前の表は AUTHORITY_CODE/<表>.psv にする。
    ファイル名の glob では LOCALITY と STREET_LOCALITY を分けられないので、表ごとのフォルダに分ける。
    """
    base = name.rsplit("/", 1)[-1]
    authority = re.fullmatch(r"Authority_Code_(.+)_AUT_psv\.psv", base)
    if authority:
        return f"AUTHORITY_CODE/{authority[1]}.psv" if authority[1] in AUTHORITY_CODES else None
    state_table = re.fullmatch(r"([A-Z]+)_(.+)_psv\.psv", base)
    if state_table and state_table[1] in state_codes and state_table[2] in TABLES:
        return f"{state_table[2]}/{state_table[1]}.psv"
    return None


def expected_files(state_codes: list[str]) -> set[str]:
    return {f"{t}/{s}.psv" for s in state_codes for t in TABLES} | {
        f"AUTHORITY_CODE/{a}.psv" for a in AUTHORITY_CODES
    }


def header(path: Path) -> list[str]:
    with path.open(encoding="utf-8-sig") as handle:
        return handle.readline().rstrip("\r\n").split("|")


def missing_columns(relative: str, columns: list[str]) -> list[str]:
    table = relative.split("/", 1)[0]
    expected = ["CODE", "NAME"] if table == "AUTHORITY_CODE" else TABLES[table]
    return [c for c in expected if c not in columns]


def extract(zip_path: Path, state_codes: list[str]) -> list[str]:
    if PSV_DIR.exists():
        shutil.rmtree(PSV_DIR)
    written = []
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.namelist():
            target = wanted_member(member, state_codes)
            if target is None:
                continue
            (PSV_DIR / target).parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as source, (PSV_DIR / target).open("wb") as sink:
                shutil.copyfileobj(source, sink, 1 << 20)
            written.append(target)
    return written


def check_extracted(written: list[str], state_codes: list[str]) -> None:
    if missing := sorted(expected_files(state_codes) - set(written)):
        raise RuntimeError(f"zip に表が無い: {missing}")
    for relative in sorted(written):
        columns = header(PSV_DIR / relative)
        if missing := missing_columns(relative, columns):
            raise RuntimeError(f"{relative} に列が無い: {missing}（列: {columns}）")
        # 列の並びが変わったときに気づけるよう、1 つの州と全国の表の列をログに出す
        if relative.endswith(f"/{state_codes[0]}.psv") or relative.startswith("AUTHORITY_CODE/"):
            logger.info(f"  {relative}: {'|'.join(columns)}")


def write_records(records: dict[str, dict]) -> None:
    lines = "".join(json.dumps(records[f], ensure_ascii=False) + "\n" for f in sorted(records))
    write_atomic(SOURCE_FILES, lines.encode())


def download_gnaf() -> None:
    package = json.loads(fetch(PACKAGE_URL, user_agent=USER_AGENT))["result"]
    resource = latest_zip(package["resources"])
    file = resource["url"].rsplit("/", 1)[1]
    logger.info(f"G-NAF: {resource['name']} ({file})")
    zip_path = OUT / "raw" / file
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    record = fetch_file(resource["url"], zip_path, user_agent=USER_AGENT, timeout=1800)
    written = extract(zip_path, states())
    zip_path.unlink()
    check_extracted(written, states())
    logger.info(f"  {len(written)} 個の PSV を出した")

    allocation = OUT / "MB_2021_AUST.xlsx"
    mb_record = fetch_file(MB_ALLOCATION_URL, allocation, user_agent=USER_AGENT, timeout=600)
    write_records(
        {
            "gnaf": {"file": "gnaf", **record, "title": resource["name"].strip(), "page_url": package_page(package)},
            "mb_allocation": {
                "file": "mb_allocation",
                **mb_record,
                "title": "ASGS Edition 3 Mesh Block allocation file (MB_2021_AUST)",
                "page_url": (
                    "https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs/"
                    "edition-3-july-2021-june-2026/access-and-downloads/allocation-files"
                ),
            },
        }
    )


def package_page(package: dict) -> str:
    return f"https://data.gov.au/data/dataset/{package['name']}"
