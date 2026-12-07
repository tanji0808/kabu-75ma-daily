"""まとめ資料のPDF「株の売買ルール 手法ごとのまとめ」を作る（2026-12-07 v21 の版）。
数字は tools/methods_v21.json（tools/bt18/methods_stats.py が J-Quants の18年分で計算したもの）。
使い方: python3 tools/methods_pdf.py  → web/pdf/methods.pdf（Chromium で印刷）"""
import json, os, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "tools", "methods_v21.json"), encoding="utf-8"))
YRS = list(range(2008, 2027))
P, C = D["p"], D["c"]


def man(v):
    return f"{v:+,}万円" if v else "0万円"


def chart(ys_p, ys_c=None):
    """年ごとの利益の棒グラフ（個人＝青、法人＝橙）。"""
    vals = list(ys_p) + (list(ys_c) if ys_c else [])
    hi, lo = max(max(vals), 1), min(min(vals), 0)
    W, Hh, L = 640, 120, 44
    sc = (Hh - 20) / (hi - lo)
    y0 = 8 + hi * sc
    bw = (W - L) / len(YRS)
    out = [f'<svg viewBox="0 0 {W} {Hh + 14}" width="100%" style="max-width:640px">',
           f'<line x1="{L}" x2="{W}" y1="{y0:.1f}" y2="{y0:.1f}" stroke="#999" stroke-width="0.6"/>',
           f'<text x="{L - 4}" y="{8 + 4}" font-size="9" text-anchor="end" fill="#666">{hi:,}</text>',
           f'<text x="{L - 4}" y="{y0 + 3:.1f}" font-size="9" text-anchor="end" fill="#666">0</text>']
    if lo < 0:
        out.append(f'<text x="{L - 4}" y="{8 + (hi - lo) * sc:.1f}" font-size="9" text-anchor="end" fill="#666">{lo:,}</text>')
    series = [(ys_p, "#2f6db5")] + ([(ys_c, "#e08a2e")] if ys_c else [])
    k = len(series)
    for i, yr in enumerate(YRS):
        for j, (ys, col) in enumerate(series):
            v = ys[i]; x = L + i * bw + 2 + j * (bw - 4) / k
            top, h = (y0 - v * sc, v * sc) if v >= 0 else (y0, -v * sc)
            out.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{(bw - 4) / k - 1:.1f}" height="{max(h, 0.5):.1f}" fill="{col}"/>')
        out.append(f'<text x="{L + i * bw + bw / 2:.1f}" y="{Hh + 10}" font-size="9" text-anchor="middle" fill="#666">{str(yr)[2:]}</text>')
    out.append("</svg>")
    leg = '<span style="color:#2f6db5">■</span> 個人（1,000万円）' + ('　<span style="color:#e08a2e">■</span> 法人（5,000万円）' if ys_c else "")
    return f'<div class="chart">{"".join(out)}<div class="note">{leg}　単位：万円。年ごとの利益（売った日で数えています）。他の手法と同じ資金を共有した中での成績です。</div></div>'


def stats_table(side, corp=True):
    p = P["sides"].get(side); c = C["sides"].get(side) if corp else None
    cols = [("個人（1,000万円・信用1.3倍）", p)] + ([("法人（5,000万円）", c)] if c else [])
    rows = [("18年半の利益（単利）", lambda s: man(s["total"])), ("取引の回数", lambda s: f'{s["n"]}回'),
            ("勝率", lambda s: f'{s["win"]}%'), ("勝った時の平均 / 負けた時の平均", lambda s: f'{s["avgw"]:+.1f}% / {s["avgl"]:+.1f}%'),
            ("平均の保有日数（営業日）", lambda s: f'{s["days"]}日'),
            ("2008〜13 / 14〜19 / 20〜26年", lambda s: " / ".join(f"{v:+,}" for v in s["p"]) + "万"),
            ("負けた年", lambda s: f'{s["lose"]}年 / 19年')]
    t = '<table class="st"><tr><th></th>' + "".join(f"<th>{H.escape(n)}</th>" for n, _ in cols) + "</tr>"
    for lab, f in rows:
        t += f"<tr><td>{lab}</td>" + "".join(f"<td>{f(s)}</td>" for _, s in cols) + "</tr>"
    t += "</table>"
    return t + chart(p["years"], c["years"] if c else None)


def method(no, title, lead, cond, sell, unit, side, corp=True):
    return f'''<section class="m"><h2>{no}. {title}</h2><p class="lead">{lead}</p>
<div class="two"><div><h3>買う条件</h3><ul>{"".join(f"<li>{x}</li>" for x in cond)}</ul></div>
<div><h3>売り方</h3><ul>{"".join(f"<li>{x}</li>" for x in sell)}</ul><h3>1回の金額</h3><p>{unit}</p></div></div>
<h3>18年半の成績（2008年5月〜2026年11月）</h3>{stats_table(side, corp)}</section>'''


def comp_table(rows, who):
    t = f'<h3>{who}</h3><table class="ct"><tr><th>年</th><th>年初の資金</th><th>利益（税引き前）</th><th>税金</th><th>税引き後</th><th>年末の資金</th></tr>'
    for y, e, g, tx, net, end in rows:
        t += f"<tr><td>{y}</td><td>{e:,}万</td><td>{g:+,}万</td><td>{tx:,}万</td><td>{net:+,}万</td><td>{end:,}万</td></tr>"
    return t + "</table>"


pc_end = D["p_comp"][-1][-1]; cc_end = D["c_comp"][-1][-1]
h16p = P["h2516"]; h16c = C["h2516"]
rows16 = "".join(f"<tr><td>{y}</td><td>{a:+,}万</td><td>{b:+,}万</td></tr>" for y, a, b in zip(YRS, h16p, h16c) if y >= 2018)
rows16 += f"<tr><td><b>合計</b></td><td><b>{sum(h16p):+,}万</b></td><td><b>{sum(h16c):+,}万</b></td></tr>"

body = f'''
<h1>株の売買ルール 手法ごとのまとめ</h1>
<p class="sub">2026年12月7日版・ルール v21（12月6日決定）。J-Quants のデータで2008年5月〜2026年11月（18年半・リーマン・ショックを含む）を検証。
東証一部／プライムだった全銘柄（上場廃止も含む）、手数料往復0.2%（IPOは0.3%）と信用の金利・貸株料を引いた後、税引き前。</p>
<div class="tiles">
<div class="tile"><div class="k">個人 18年半の利益（単利）</div><div class="v">{man(P["total"])}</div><div class="k">1,000万円・信用1.3倍</div></div>
<div class="tile"><div class="k">個人 いちばん減った時</div><div class="v">{P["dd"]:,}万円</div><div class="k">負けた年 {P["lose"]}年</div></div>
<div class="tile"><div class="k">法人 18年半の利益（単利）</div><div class="v">{man(C["total"])}</div><div class="k">5,000万円・現物のみ</div></div>
<div class="tile"><div class="k">法人 いちばん減った時</div><div class="v">{C["dd"]:,}万円</div><div class="k">負けた年 {C["lose"]}年</div></div>
</div>
<div class="box"><b>税引き後の複利で2008年から回すと</b>：個人 1,000万円 → <b>約{pc_end / 1e4:.2f}億円</b>、法人 5,000万円 → <b>約{cc_end / 1e4:.2f}億円</b>（最後のページに年ごとの表）。<br>
<b>12月6日の変更（v21）</b>：IPOの損切り −10%→−15%、窓あけ下げは利確+15%をやめて損切り −10%→−15%。
2008〜2017年で良い設定を選び、2018〜2026年で確かめました。個人の全体で、単利 +9,730万→{P["total"]:+,}万円、複利 7.64億→{pc_end / 1e4:.2f}億円、負けた年 2年→{P["lose"]}年
（いちばん減った時は −298万→{P["dd"]:,}万円と少し深くなります）。<br>
<b>ここからはルールを固定して、実際の成績の記録を取ります。</b></div>

<h2>3つの口座と使う手法</h2>
<table class="ct"><tr><th>手法</th><th>個人</th><th>法人</th><th>自動売買</th></tr>
<tr><td>新高値ブレイク</td><td>○</td><td>○（月1回見直し）</td><td>○</td></tr>
<tr><td>IPOセカンダリー</td><td>○</td><td>○</td><td>○</td></tr>
<tr><td>IRトレード</td><td>○</td><td>○</td><td>○</td></tr>
<tr><td>リバウンド</td><td>○</td><td>○</td><td>○</td></tr>
<tr><td>窓あけ下げ</td><td>○</td><td>—</td><td>○</td></tr>
<tr><td>権利取り前</td><td>○</td><td>○</td><td>○</td></tr>
<tr><td>月末月初</td><td>○</td><td>○</td><td>○</td></tr>
<tr><td>空売り</td><td>○</td><td>—</td><td>—</td></tr>
<tr><td>2516の保険（売り）</td><td>○</td><td>信用口座ができたら</td><td>—</td></tr>
<tr><td>下げ切りの2516（買い）</td><td>○</td><td>○</td><td>○（手で注文）</td></tr>
<tr><td>年末の反発</td><td>別枠</td><td>○</td><td>—</td></tr>
<tr><td>75日線の買い</td><td>休止</td><td>—</td><td>—</td></tr></table>
<table class="ct"><tr><th>口座</th><th>資金</th><th>やり方</th><th>利益（単利）</th></tr>
<tr><td>個人</td><td>1,000万円（信用で1.3倍まで）</td><td>「今日の売買」ページ。1回は新高値4%・IR／IPO／窓あけ下げ7%・リバウンド9%（荒れた相場で2倍）</td><td>{man(P["total"])}</td></tr>
<tr><td>法人</td><td>5,000万円（現物のみ）</td><td>eスマート証券のアプリで朝に注文。1回はIR・IPO 5%・新高値4%・リバウンド9%。売買代金の5%まで</td><td>{man(C["total"])}</td></tr>
<tr><td>自動売買</td><td>300万円</td><td>100株単位。kabuステーションAPI（準備中・今は練習モード）</td><td>{man(D["auto"])}（目安）</td></tr></table>
<p class="note">自動売買の数字は、個人と同じ手法を信用なし・空売りなし・2516なしで回した目安です（100株の端数は入れていません）。
現物の手法は同じ資金を共有し、同じ日に候補が重なった時は 窓あけ下げ → 権利取り前 → 月末月初 → リバウンド → IPO → 新高値 → IR の順に枠を使います。
過去のデータでの計算で、これからも同じになる保証はありません。ルールは同じ過去データを見ながら何度も調整したので、実際の成績はこれより悪くなりやすいと考えてください。</p>
''' + method(1, "新高値ブレイク", "52週高値を終値で初めて上に抜けた銘柄を、翌朝の寄りで買います。強い銘柄に乗って、大きく伸びた分を最後まで取りにいく手法です。",
             ["終値が52週高値を初めて上に抜けた（その高値は5営業日以上前）。20日平均の売買代金3,000万円以上。",
              "100点満点の点数が60点以上（割安さ・ファンダメンタル・相場全体の強さ・配当・業種の空売り比率・決算の近さ・信用買い残・安値からの上昇など）。",
              "業績予想の下方修正なし・相対的な強さ50以上・空売り残高の報告が合計4%未満・信用取引の注意に載っていない。",
              "見送り：市場全体の新高値ブレイクが多すぎる時（直近の件数が430件超）と、米S&P500が200日線より下の時。"],
             ["翌朝の寄りで買い、買値の−6%に損切りの逆指値。利確はしません。",
              "個人：終値で+20%に届いたら、そこからは「終値の最高値−20%（最低でも買値）」で追いかけます（毎日見直し）。",
              "法人：21営業日ごと（月1回）に見直し、終値の最高値が買値+25%以上なら逆指値を「最高値−20%（最低でも買値）」へ。",
              "120営業日で手じまい。"],
             "個人：資金（元手×1.3）の4%・12銘柄まで。法人：資金の4%・12銘柄まで（売買代金の5%まで）。", "新高値") + \
    '<p class="note"><b>12月7日の確認</b>：点数の条件は2016年12月からのデータで決めたので、2008〜2016年は条件づくりに使っていない期間です。その期間でも点数60以上は60未満より1回あたり +2.9%対+1.9% と効いていました。'\
    'ただし2017〜2021年は条件なしでほぼ横ばいで、年による波が大きい手法です（勝率3割前後で、大きく勝つ回で稼ぎます）。</p>' + \
    method(2, "IPOセカンダリー", "上場1年以内の銘柄が、上場来高値を初めて上に抜けた時に買います。上場直後の売りが一巡し、新しい上昇に入るところを狙います。",
           ["上場から250営業日以内に、終値が上場来高値を初めて上に抜けた（上場から10営業日以上・その高値は5営業日以上前）。",
            "20日平均の売買代金1.43億円以上。",
            "4つのうち2つ以上：上場来高値からの下げが44%以内／決算から21日以内／上場来高値から21営業日以上／TOPIXが52週高値圏でない。",
            "信用取引の注意に載っていない・直近60日の上昇が58%未満。"],
           ["翌朝の寄りで買い、<b>−15%で損切り</b>・+30%で利確（OCO注文）。", "120営業日で手じまい。",
            "12月6日に損切りを−10%→−15%に変更（損切りになる割合 58%→42〜47%、1回あたりの儲けは前半・後半とも増加）。"],
           "個人：資金（元手×1.3）の7%・10銘柄まで。法人：資金の5%・10銘柄まで。", "IPO") + \
    method(3, "IRトレード", "業績の上方修正などの良いIRが出て、その日に強く上がって引けた銘柄を翌朝に買い、業績の見直し買いが続く間（約3か月）持ちます。",
           ["上方修正+15%以上・今期予想+5%以上の引き上げ・来期予想+20%以上のどれか。", "その日+5%以上上がり、高値の近くで引けた。",
            "TOPIXが50日線より上・発表前20日の上昇+30%以下・時価総額700億円以下・営業利益率4.6%以上・売買代金3,000万円以上・同じ銘柄は90日に1回。"],
           ["翌朝の寄りで買い、買値−10%に損切りの逆指値。", "利確はせず、60営業日目の引けで売ります。"],
           "個人：資金（元手×1.3）の7%・20銘柄まで。法人：資金の5%・20銘柄まで。", "IR") + \
    '<p class="note"><b>12月7日の確認</b>：条件づくりに使っていない2008〜2016年でも、本番の条件で1回 +6.2%（勝率43%）と効いていました（2017〜2021年 +4.6%、2022〜2026年 +4.0%）。'\
    '儲けの元は、知らせの中身より「発表のあとに強く上がって引けたこと」の方が大きいようです。</p>' + \
    method(4, "リバウンド", "短い間に売られすぎた銘柄を、翌朝さらに安い指値で拾い、数日の戻りで売ります。下げ相場で稼げるので、他の手法の穴埋めになります。",
           ["25日線より20%以上下・5日間で20%以上下落・安値の近くで引けた（引けの位置30%未満）。売買代金1億円以上。",
            "見送り：直近5日に新高値ブレイクが2件未満の日と、その日のTOPIXが−1%より大きく下げた日。",
            "見送り：日経平均が200日線より下で、TOPIXの20日の下げが−3%より小さい時（じわじわ下げる相場）。"],
           ["翌朝、前日終値の−3%に指値（その日だけ・届かなければ買わない）。",
            "買えたら買値−10%に損切りの逆指値と、「合図の日の25日線×0.95」に利確の指値（OCO）。",
            "どちらにも届かなければ、買った日を1日目として5日目の引けで売ります。"],
           "個人：資金（元手×1.3）の9%・10銘柄まで、合計で資金の30%まで。米VIXが20以上の時は2倍（上限1,000万円）、信用評価損益率（推定）が−10%以下の大底ではリバウンドだけ枠を2倍まで。法人：資金の9%・合計で資金の40%まで。", "RB") + \
    method(5, "窓あけ下げ", "多くの銘柄が大きく下げて始まる「急落の朝」のあとの数日だけ、大きく下げて始まった銘柄を寄りで買い、その日〜翌日の戻りを取ります。",
           ["監視リスト：前日の終値が25日線より5%以上下・20日平均の売買代金1億円以上・決算発表から3日以内でない。",
            "監視リストのうち20銘柄以上が−5%以下で始まった朝が「急落の朝」。暴落の初日は負けやすいので見送り、そのあと5営業日のあいだだけ使います。",
            "その5営業日のあいだ、−5%以下で始まった銘柄を下げの大きい順に10銘柄まで寄りで買います。",
            "見送り：TOPIXが60営業日で−25%以下まで下げている大暴落の最中と、日経平均が200日線より20%以上下の深い下げ相場。"],
           ["<b>利確はしません。−15%で損切り</b>の逆指値。", "損切りに届かなければ翌日の引けで売ります。",
            "12月6日に変更（利確+15%をやめ、損切り−10%→−15%。損切りになる割合 8%→1%）。"],
           "個人：資金（元手×1.3）の7%・10銘柄まで、合計で資金の40%まで。法人では使いません（朝の確認が必要なため）。", "GD", corp=False) + \
    method(6, "権利取り前", "3月・9月の権利付き最終日の前は、配当目当ての買いで市場全体が上がりやすい傾向があります。その約2週間だけTOPIX連動ETFを持ちます。",
           ["3月・9月の権利付き最終日の10営業日前。"],
           ["その日の引けでTOPIX連動ETF（1306）を買い、権利付き最終日の引けで売ります。"],
           "個人・法人とも資金の20%（年2回）。", "KR") + \
    method(7, "月末月初", "月末から月初にかけては、給料日や月初の資金の流入で相場が上がりやすい傾向があります（「月末月初効果」）。",
           ["毎月、月末の4営業日前。3月・9月は権利取り前と重なるので、そちらを優先します。"],
           ["その日の引けでTOPIX連動ETF（1306）を買い、翌月の3営業日目の引けで売ります。"],
           "個人・法人とも資金の10%（毎月1回）。", "TM") + \
    method(8, "空売り", "上がりすぎて崩れ始めた銘柄を空売りします。個人の口座だけで使います（信用の建玉で別枠）。",
           ["終値で+1σを上から割った日（その前の10日のうち5日以上は+1σより上）。貸借銘柄だけ・出来高20万株以上。",
            "10日でTOPIXより5%以上弱い・割高の点数1以上・信用買い残が発行済株式の1.0%以上・買い残の4週間の増加2割未満・直近90日に上方修正なし。",
            "見送り：海外投資家が直近4週で大きく売り越している時。休む：米VIXが32以上の時は新しい空売りをしない。"],
           ["翌朝の寄りで空売り。終値が+1σを超えたら翌朝損切り。",
            "終値が−1σを割ったら、毎日「25日線に買い戻しの逆指値」と「−2σに買い戻しの指値」を入れます。"],
           "個人：点数で金額が決まり（0点50万〜3点以上200万を資金の規模で調整）、10銘柄まで。法人では使いません。", "空売り", corp=False) + f'''
<section class="m"><h2>9. 年末の反発（個人の別枠1,000万円）</h2>
<p class="lead">その年に大きく下げた銘柄は、年末の節税売りが終わると戻りやすい傾向があります。年末から年明けの約2週間だけ持ちます。</p>
<ul><li>その年に40%以上下げた銘柄（売買代金3,000万円以上）を、下げの大きい順に20銘柄。大納会の5営業日前の引けで買い、1月の5営業日目の引けで売ります。</li>
<li>個人：別枠1,000万円を20銘柄に分けます（1銘柄50万円）。法人：資金の1%ずつ20銘柄。</li>
<li>10年の成績：+415万円（10回）・負けた年 1年 / 10年。別枠なので、上の手法やこの資料の合計には含めていません。</li></ul></section>

<section class="m"><h2>10. グロース250ETF（2516）の保険と、下げ切りの買い</h2>
<p class="lead">今の手法で買う株は、相場が急落する時にグロース株と一緒に下がりやすいです。持っている株の半分の金額だけグロース250ETFを信用で売っておくと、一緒に下がった時の損を打ち消せます（保険）。
さらに、グロース株が急落し切った所では売りをやめて2516を買い、反発を取ります。</p>
<div class="two"><div><h3>保険（個人だけ・制度信用）</h3><ul>
<li>持っている株の金額の半分だけ、2516を制度信用で新規売り（10株単位）。週1回（月曜の朝）、目標との差が±20%を超えたら売り増し・返済買いで合わせる。</li>
<li>制度信用は6か月で期日。期日の1か月前に返済買いして、同じ日に同じ数を新規売りし直す。</li>
<li>2516が上がって売りが損をしていても、保険なので2516だけで損切りはしない。</li></ul></div>
<div><h3>下げ切りの買い（個人・法人・自動売買）</h3><ul>
<li>合図：2516の終値が25日線より15%以上下の日。</li>
<li>翌朝、2516の売りを全部返済買いし、資金の20%（上限2,000万円・法人などは余っているお金の範囲）で2516を買う。</li>
<li>合図の日から20営業日目の引けで売り、保険の売りに戻す。</li></ul></div></div>
<h3>2516の損益（2018年2月〜・単利）</h3>
<table class="ct"><tr><th>年</th><th>個人（保険＋下げ切りの買い）</th><th>法人（下げ切りの買いだけ）</th></tr>{rows16}</table>
<p class="note">保険の売りは、グロース株が上がる年は損、下がる年は利益になります。役目は利益を増やすことより、持ち株と一緒に急落した時の含み損を浅くすることです。</p></section>

<section class="m"><h2>参考：75日線の買い（休止中）・サイトを作る前の信用の買い</h2>
<p>75日線を上抜けた銘柄を買う、最初に作った手法です。検証で、この分の資金をIR・IPO・リバウンド・窓あけ下げに回した方が全体の利益が増えたため、今は休止しています。
サイトを作る前に75日線トレードで建てた信用の買いは、「今日の売買」ページの一番上に別に表示し、75日線のルールで毎日判定します（最長120営業日・制度信用の期日より前に手じまい）。</p></section>

<section class="m"><h2>2008年からの複利（税引き後）</h2>
<p class="note">毎年その年の初めの資金で回し、税金を引いた残りを次の年に足していく計算です。税金は個人が利益の20.315%、法人は800万円までが25%・それを超える分が34%と仮定し、負けた年の損は翌年の利益と相殺しています。
2516の保険と下げ切りの買いを含みます（2018年から）。個人は1回の金額を1,000万円かつ売買代金の2%まで、法人は売買代金の5%まで。2026年は11月まで。</p>
{comp_table(D["p_comp"], "個人（1,000万円スタート・信用1.3倍）")}
{comp_table(D["c_comp"], "法人（5,000万円スタート・現物のみ）")}
<p class="note">2008〜2012年はほぼ横ばいで、増え始めるのは2013年からです。資金が大きくなるほど、注文で値段が動く影響が計算より大きくなるかもしれません。</p></section>
'''

CSS = """@page{size:A4;margin:12mm}body{font-family:"Noto Sans CJK JP","Noto Sans JP",sans-serif;color:#1d1c1a;font-size:10.5pt;line-height:1.55}
h1{font-size:18pt;margin:0 0 4px}h2{font-size:13.5pt;border-left:5px solid #1f4e79;padding-left:8px;margin:18px 0 6px}h3{font-size:10.5pt;margin:8px 0 3px;color:#1f4e79}
.sub,.note{color:#555;font-size:9pt}.lead{margin:2px 0 6px}.tiles{display:flex;gap:6px;margin:8px 0}.tile{flex:1;border:1px solid #ccd;border-radius:6px;padding:6px 8px}
.tile .k{font-size:8.5pt;color:#555}.tile .v{font-size:14pt;font-weight:700}.box{background:#f3f7ff;border:1px solid #b7c9ea;border-radius:6px;padding:8px 10px;margin:8px 0}
table{border-collapse:collapse;width:100%;margin:4px 0}th,td{border:1px solid #ccd;padding:3px 6px;font-size:9pt}th{background:#eef3f8}td{text-align:right}td:first-child{text-align:left}
.ct td{text-align:center}.two{display:flex;gap:14px}.two>div{flex:1}ul{margin:2px 0;padding-left:18px}li{margin:1px 0}
.m{break-inside:auto}h2,h3{break-after:avoid}.chart{margin:4px 0 2px;break-inside:avoid}table{break-inside:avoid}"""

doc = f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>株の売買ルール 手法ごとのまとめ</title><style>{CSS}</style></head><body>{body}</body></html>'
if __name__ == "__main__":
    import subprocess, tempfile
    out = os.path.join(ROOT, "web", "pdf", "methods.pdf")
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(doc); src = f.name
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
          f"await p.goto('file://{src}');await p.pdf({{path:{json.dumps(out)},format:'A4',printBackground:true}});await b.close();}})();")
    subprocess.run(["node", "-e", js], check=True)       # Chromium（Node の Playwright）で印刷
    os.unlink(src)
    print("saved", out)
