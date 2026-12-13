# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

## 仕組み

1. `pipelines/gnaf.py` が data.gov.au の CKAN（`package_show`）から G-NAF の GDA2020 版 PSV の zip（約 1.7GB）を取り、使う表だけを `data/gnaf/psv/<表>/<州>.psv` に出して zip を消す。表に要る列が無ければ止まる
2. 同じスクリプトが ABS のメッシュブロック割当表（`MB_2021_AUST.xlsx`、ASGS 第 3 版）を取り、取得の記録を `data/gnaf/source_file.ndjson` に書く
3. dbt が `models/address/` の raw → stg → mart で `address.addresses` と `address.source_files` を作る

G-NAF は四半期ごと（2・5・8・11 月）に出る。Apply は毎月 1 回動き、新しい版が出ていれば取り込む。

## 動かす

```bash
git clone https://github.com/queria-io/dataset-shared.git shared
uv sync
uv run --group dev pytest
uv run python -c "import main; main.fetch()"   # GNAF_STATES=ACT で州を絞れる
uv run dbt build --profiles-dir ci             # 公開しないビルド
scripts/build.sh                               # ビルドして Queria に公開する
```

main に入ると GitHub Actions の Apply（`.github/workflows/sync.yml`）が Queria に公開する。

## ライセンス

G-NAF は Open G-NAF End User Licence Agreement（CC BY 4.0 に、郵送用の住所リストを作ることの禁止を足したもの）で配られている。CC0 にはできない。README.md の帰属表示と注意書きを消さないこと。tabledoc のライセンス `AU-OPEN-GNAF` と、コード体系 `au.mb`・`au.sa1`・`au.postal_code` は tabledoc の PR で足した。
