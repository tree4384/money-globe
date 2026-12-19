# このリポジトリで作業するClaudeへ

「お金の流れ」アプリ(地球儀でお金の流れを見る。GitHub Pages で公開)。持ち主はタイチ。

## つくり
- index.html(画面と処理)、data.js(数字と出典)、countries.json(国境。world-atlas 110m を GeoJSON にして座標を小数2けたに丸めたもの)、vendor/globe.gl.min.js(地球儀。npm の globe.gl)。
- 画面は1つだけ(rAll。タイチの希望で全部を一体化): 地球儀に 国どうしの貿易の線(レーザー)・お金が集まる国のヒート・入ってきた投資の柱(水色)・国の札に取引額と今の為替(日本の札にはBTC) をいっしょに出す。パネルは 要約(#panel1)→「● リアルタイム相場」= TradingView のシングルクォートを1列×10行のカード(高さ66pxでそろえる。2列だと銅などの値段がはみ出した)で1画面に(#tv・#tvw .tvq。スクロールしないで全部見たいというタイチの希望。「その他」のタブはやめた。タイチのウォッチリストと同じ10銘柄・同じ順番: 日経225 CAPITALCOM:J225(CME:NIY1! は埋め込みで「TradingViewでのみご利用可能」になるので先物に連動するCFDに)・ナスダック100 CAPITALCOM:US100・国債2年・10年(TVC:JP02Y/JP10Y も埋め込み不可なので、財務省の国債金利を自前のカード .jq で。jgb.json を GitHub Actions(.github/workflows/jgb.yml・tools/jgb.py)が平日に更新。前営業日の値。タップで TradingView のページ)・ドル円 CAPITALCOM:USDJPY・ユーロ円 CAPITALCOM:EURJPY・金 CAPITALCOM:GOLD・銅 CAPITALCOM:COPPER・WTI CAPITALCOM:OIL_CRUDE・BTCJPY は Capital.com に円建てがないので BITFLYER:BTCJPY。タイチの希望でできるだけ Capital.com にそろえる。カード右上の TradingView のマークは、無料ウィジェットの利用条件で出典表示が必要なので隠さない)→(#panel)大きい取引の組み合わせ→国の一覧(タップで詳細: 売り先・買い元・投資・為替)→投資の一覧→出典、その下に TradingView の相場一覧。プルダウンの切り替えはやめた(rWorld・rLive・rJP・rDom は使っていない)。
- 年のゲージ(#yrbar、地球儀の上、パネルの外): 線とヒート(貿易)の年を切りかえる。▶の再生は1秒で1年で、なめらかに変わる(drawAt(TF)。TF=小数の年の位置。線の太さ・色と国の色・高さを、となりの年へ少しずつ変える。線は組み合わせごとの部品 AOBJ を使いまわして太さと色だけ書きかえる。約15コマ/秒。数字の札・一覧・光はその年の実際の数字で、年が変わったときだけ render)。投資の柱は2025年だけ。WORLD_TRADE.years に 2015〜2025 年の毎年(11年分、すべて実際の数字。補間なし)。目盛りの年の文字は5年ごと(yrl の span を left% で置く)。▶で順に再生。年を足すときは UN Comtrade で16か国×その年を1つずつ取る(1回に複数年はURLが長すぎて取れない)。
- ビットコイン・イーサリアムは bitFlyer の WebSocket(wss://ws.lightstream.bitflyer.com/json-rpc、lightning_ticker_BTC_JPY / ETH_JPY)でリアルタイム。カードの数字だけ書きかえて、上がったら緑・下がったら赤に光る。「今の動き」を離れたら切る。24時間の値動きは CoinGecko。
- 世界全体の線は、タイチの希望で「2つの国の組み合わせごとに1本」(行きと帰りを合計、太さ=金額、上位45組)。国を選んだときだけ、出る線(オレンジ)と入る線(緑)に分ける。
- 地球儀は暗すぎると見づらいので明るめ(海 #1d4f80、データのない国 #3c5574、国境 #9fb6d4)。勝手に回転しない(回転ボタンで回る)。
- 為替は Frankfurter の新しい住所 api.frankfurter.dev/v1(古い api.frankfurter.app は取れなくなった)。取れないときは open.er-api.com。
- sw.js はネットを先に見る(古い版が残って新しい版が見えない問題があったため)。
- 世界の貿易(WORLD_TRADE)は UN Comtrade の公開プレビュー API(キー不要)で、主要16か国の2025年の輸出を主な相手19か国・地域ごとに取ったもの。URLが長いと取れないので partnerCode は19+0(世界)にしぼる。同時にたくさん取ると失敗するので1つずつ。
- ヒートマップ: お金が集まる国ほど 暗い青→黄→赤 で塗り、少し盛り上げる(setHeat・hcol。金額は平方根でならす)。香港・シンガポールのように地図に形がない所は heatmaps の光で出す。国の形をタップするとその国へズーム(center)。
- 国境は world-atlas 110m(50m は iPhone で重くなるので使わない)。
- 相場の一覧は TradingView の無料ウィジェット(single-quote を銘柄ごとに。価格は自動更新。market-overview の縦の一覧はスクロールが要って不評、market-quotes は横に広くて見にくかった)。日経・国債利回りなどをキーなしで取れる無料のAPIはないので TradingView を使う。再描画で消えないよう #panel の外の #tv に置き、「今の動き」のときだけ出す。銘柄は data.js の LIVE.tv。
- 一覧への自動スクロールはしない(地球儀をさわると画面が下にずれるバグの元だった)。#globe は touch-action:none。
- 地球儀の文字は globe.gl の htmlElements(日本語を出すため)。近すぎるラベルは dedupe で順位の高いほうだけ残す。
- 「今の動き」はキー不要の API: Frankfurter(欧州中央銀行の参照レート、1日1回)・CoinGecko(約1分ごとに取り直し)。

## データの方針
- 数字はかならず公開資料から写し、data.js に出典(src・url・期間 period)を書く。推定やつくった数字は入れない。
- どこからどこへの組み合わせが公表されていないもの(投資の受け入れ・ふるさと納税)は、線ではなく柱で出す。
- 新しい月・年の資料が出たら data.js を置きかえる(貿易統計は毎月、米国は毎月、ふるさと納税・直接投資は毎年)。

## 更新したら
- sw.js の CACHE の番号を1つ上げる。
- main に push したら、Googleドライブ「電気 › アプリ」(フォルダID 1YQsuz4azDN_XaxXajJh1gUxzXai6UOeC)へ zip でバックアップし、同じアプリの古い zip はゴミ箱へ。zip は git archive で作り、Google Drive の create_file に base64Content を「sha256:<ハッシュ>:<zipの絶対パス>」で渡す(中身は書き写さない)。名前は「お金の流れアプリ_YYYY-MM-DD_HHMM_<コミット7桁>.zip」。

## 言葉づかい(2026-12-19)
- タイチの希望で、画面の文は「出る・入る」のような くだけた言葉ではなく、きちんとした用語で書く(輸出・輸入・輸出入計・二国間貿易額・対内直接投資・為替レート・主な輸出先/輸入元 など)。説明文は「です・ます」。

## 見た目
- ほかの自作アプリ(電圧降下など)のダークに合わせた濃いスレート。アクセントは青 #5aa2ff、出ていくお金=オレンジ #ff9f5a、入ってくるお金=緑 #4fd1a5。
- タイチの方針: ボタンの文言は短く、画面はむだに縦に長くしない、入力欄へ勝手に進まない。
