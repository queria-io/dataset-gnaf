"""G-NAF（オーストラリアの全住所）のデータパイプライン。

1. gnaf: G-NAF の zip とメッシュブロック割当表を取得して data/gnaf/ に書く
2. dbt: dbt ビルド
"""

import logging

from dbt.cli.main import dbtRunner

from pipelines import gnaf

logging.basicConfig(level=logging.INFO, format="%(message)s")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def fetch():
    gnaf.download_gnaf()


def main():
    fetch()
    dbt_build()


if __name__ == "__main__":
    main()
