{# ABS のメッシュブロック割当表（ASGS 第 3 版）。メッシュブロックが属する SA1 などを持つ。値はすべて文字列。 #}

select * from read_xlsx('data/gnaf/MB_2021_AUST.xlsx', header = true, all_varchar = true)
