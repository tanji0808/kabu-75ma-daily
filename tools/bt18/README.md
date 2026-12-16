# 18年半の検証（全手法を組み合わせて資金を回すシミュレーション）

web/backtest.html・個人／法人／ミニ株／自動売買ページの「18年半」の数字
（個人1,000万円：単利 +9,810万円・最大の落ち込み −295万円（決済ベース）／−309万円（含み込み）・
税引き後の複利 約7.86億円 など）を作った計算一式。2026-11-28〜12-03 に作業用の環境で使ったものを、
ほぼそのまま入れている（ルールは変えていない。ファイル名は作業時のまま）。

## 前提（パス）

スクリプトは作業時の絶対パスを使っている。同じ場所に置くのがいちばん簡単：

```
/home/claude/bt18   … このフォルダ（tools/bt18）。中間ファイル（*.pkl）もここにできる
/home/claude/jqp    … prep/ の前処理スクリプトと、その出力（bars_long.pkl・prices.pkl・extra.pkl）
/home/claude/jqb    … J-Quants の一括データ（リリース jq-* からダウンロード）
/home/claude/k18    … このリポジトリの複製。data/jq/ を2008年からの全履歴に置き換えたもの
```

例：`ln -s $PWD/tools/bt18 /home/claude/bt18`、`mkdir /home/claude/jqp && cp tools/bt18/prep/*.py /home/claude/jqp/`

Python 3.11以上、pandas・numpy。メモリは 8GB 以上（nh_full.pkl・bars_long.pkl が大きい）。
J-Quants のデータは個人利用のみ。データそのものはリポジトリに入れない。

## データの準備（最初に1回）

1. `python3 prep/jqb_dl.py` … リリース jq-*（プレミアムプラン時に一括取得したもの）を /home/claude/jqb に落とす（gh が必要）
2. `git clone https://github.com/tanji0808/kabu-75ma-daily /home/claude/k18`
3. `python3 /home/claude/jqp/build_panel.py` … 日足の一括データ → bars_long.pkl
4. `python3 /home/claude/jqp/make_dict.py` … 銘柄ごとの株価（調整済み）prices.pkl・extra.pkl
5. `python3 /home/claude/jqp/make_data.py` … k18/data/jq/ に2008年からの決算・信用残・TOPIX・空売り比率など
6. `python3 /home/claude/jqp/adjust_data.py` … 決算の1株あたりの値と信用残の株数を、株価と同じ分割調整にそろえる
7. `python3 /home/claude/jqp/step7.py newhigh`・`ir`・`margin`、そのあと `trail`
   … k18 の backtest/*.csv.gz（newhigh_candidates_11y・ir_events・margin_pl・nh_trail_freq）を2008年から作る。
   リポジトリのツールを、yfinance・JPXの代わりに prices.pkl と universe.csv で動かす（IRの「2016-12-01より前は捨てる」も外す）。
   **注意**：先に `mv /home/claude/k18/data/jq/splits.csv.gz /home/claude/k18/data/jq/splits.csv.gz.repo_only` をする。
   リポジトリの splits.py（2026-12-03）が、adjust_data.py で調整済みの決算・信用残をもう一度分割で割ってしまうため。
8. 中間ファイルは t1/t2/t3 が /home/claude/k18 に書くので、bt18 から見えるようにつなぐ：
   `cd /home/claude/bt18; for f in ipo gd kr rb nh_full; do ln -sf /home/claude/k18/$f.pkl $f.pkl; done`
   ほかに mkt.py・val.py・shorts.py・features.py・exits_gen.py・exits_gen2.py を一度ずつ動かす（ai3.py の読み込みの連鎖で使う）。
   IX.pkl は hedge_idx.py の先頭3行（指数の終値の表）だけで作れる（k18 に置く）。

2026-12-07 に、この手順で作り直して `python3 ai3.py 0` が 単利 9730・複利 7.64億（元の 9810・7.86億とほぼ同じ）になった。
v20→v21 の比較は `python3 v21cmp.py`（単利 9730→9916・複利 7.64→8.63億・負けた年 2→1・落込 −298→−319）、
新高値・IRの条件を、条件を決めた時に無かった2008〜2016年で確かめるのは `python3 nhir_half.py`。

## 手法ごとの売買の記録（中間ファイル）

/home/claude/bt18 で、この順に：

```
python3 t1.py        # ipo.pkl・kr.pkl・gd.pkl
python3 t2.py        # ir.pkl・gd.pkl・rb.pkl
python3 t3.py        # nh_full.pkl（新高値の候補・全部）・rb.pkl
python3 hedge_idx.py # IX.pkl（指数。2516の保険・下げ切りの判定）
python3 basket.py    # basket_hb.pkl（保険の比較用。基準の計算には不要）
python3 rb2516.py    # rb2516.pkl
```

空売りの候補は、実行時に pool.py → methods.py・nh_ir.py の中で作る。

## 基準の数字を出す

```
python3 ai3.py 0
```

出力の例（2026-12-01）：
`今(sim4で再現)  単利  9810 落込  -295 含み  -309 負0 期1567/3240/5003 ... | 複利 7.86億 ... 含み%最悪-32 ... 平均-12.4`

- 本体：ai3.py の sim4（資金の割り振り・手法ごとの上限・売買代金2%・信用1.3倍）
  と ai2.py の ev()（2516の保険・金利2.8%・年ごとに税20.315%を引いて翌年の元手にする複利）。
- 手法ごとの1回の金額・上限は ai2.py が読み込む comp_mtm.py → comp_cmp.py → … の先頭部分（useP・unP・CF['休む']）。
- 日ごとの損益の内訳は `python3 basedump.py` → base_series.pkl。
- 法人：corp_vs.py・corp18.py、余ったお金：idle25.py・idle1306.py、75日線（空いたお金）：ma75add.py。

## ルールを変えて試すとき

手法の出口（損切り・利確・期限）は、t1/t2/t3 が作る各 *.pkl の ret・exit に入っている
（IPO は methods.py の ipo(stop, tp, hold)、窓あけ下げは methods.py の gd(gap_th, dev_th, tv_th, crash_n, win, tp, stop)、
新高値は nh_ir.py の nh()・backtest/nh_trail_freq、IR は nh_ir.py の ir()、リバウンドは methods.py の rb()）。
t1.py・t2.py が呼ぶときの引数（既定値かどうか）が、基準の数字を作ったときの設定。出口を変えたら、その手法の
中間ファイルを作り直してから `python3 ai3.py 0` を動かす。本番のルール（forward_test2.py）とは別のコードなので、
変えた数字が両方で同じになっているか確かめること。

## 買い増し（ピラミッディング）の検証（2026-12-16）

`python3 gen_add.py`（買い増しの取引を作る）→ `python3 addsim.py 0〜6`（1つずつ。同時に3つ以上はメモリ不足になる）。
買い増しは優先度が一番最後（新しい合図を全部入れたあと、お金が残っていれば）・元の取引を持っている時だけ・元と同じ日に売る。

| パターン | 単利 | 期 08-14/14-20/20-26 | 複利 | 含み%最悪 |
|---|---|---|---|---|
| 今（v21・なし） | 9916 | 1860/3331/4725 | 8.63億 | −32 |
| 新高値 +10% | 9542 | 2050/2640/4852 | 8.75億 | −27 |
| 新高値 +10%・余り30%以上 | 9986 | 1998/3331/4658 | 8.70億 | −32 |
| 新高値 +5% | 9476 | 1951/3090/4435 | 9.09億 | −25 |
| 新高値・IPO・IR +10% | 10265 | 2083/3481/4701 | 9.33億 | −27 |
| リバウンド −5%（ナンピン） | 10146 | 1926/3385/4834 | 8.69億 | −32 |
| 新高値 +10%・余り50%以上 | 9924 | 1937/3315/4671 | 8.71億 | −32 |

いちばん良い「新高値・IPO・IR +10%」でも単利 +3.5%・直近（2020〜26）は −24万円。差が小さく、期間によって逆になるので採用しない（2026-12-16）。

## 上方修正・増配・下方修正の検証（2026-12-16）

発表ごとの値動き（k18/backtest/ir_events.csv.gz・2008〜2026・約20万件）：増配は前半 +0.45%／後半 −1.30%（反応ありで、−10%損切り・+30%利確・60日）で効かない。
上方修正 +5〜15%＋反応は前半 +4.33%・後半 +3.81%（今のIR +3.23%・+2.94%）。新高値で直近60日に下方修正・減配があった銘柄は −1.48%（35回）。

`python3 irvar.py`（IRの上方修正のしきい値を変えた取引一覧）→ `python3 revsim.py 1〜5`（同時に2つまで）。

| パターン | 単利 | 期 08-14/14-20/20-26 | 複利 | 負けた年（単利/複利） | 含み%最悪 |
|---|---|---|---|---|---|
| 今（v21） | 9916 | 1860/3331/4725 | 8.63億 | 1/1 | −32 |
| IR 上方修正 +5%以上 | 10069 | 1985/3251/4834 | 8.83億 | 1/2 | −25 |
| IR 上方修正 +10%以上 | 9966 | 1904/3277/4784 | 8.79億 | 1/1 | −30 |
| 新高値で下方修正・減配を外す | 9932 | 1857/3347/4728 | 8.64億 | 1/1 | −32 |
| IR +5%・新高値で下方修正を外す | 10086 | 1981/3268/4837 | 8.80億 | 1/2 | −25 |

どれも差が小さく（単利 +0.2〜1.7%）、2014〜20年は悪くなるものもある。ルールは変えない（2026-12-16）。
