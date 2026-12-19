# このリポジトリで作業するClaudeへ

「お金の流れ」アプリ(地球儀でお金の流れを見る。GitHub Pages で公開)。持ち主はタイチ。

## つくり
- index.html(画面と処理)、data.js(数字と出典)、countries.json(国境。world-atlas 110m を GeoJSON にして座標を小数2けたに丸めたもの)、vendor/globe.gl.min.js(地球儀。npm の globe.gl)。
- 画面は1つだけ(rAll。タイチの希望で全部を一体化): 地球儀に 国どうしの貿易の線(レーザー)・お金が集まる国のヒート・入ってきた投資の柱(水色)・国の札に取引額と今の為替(日本の札にはBTC) をいっしょに出す。パネルは 要約(#panel1)→「● リアルタイム」= TradingView の一覧(#tv。タイチのウォッチリストと同じ10銘柄・同じ順番: 日経225先物 CME:NIY1!・ナスダック100 CAPITALCOM:US100・国債2年・10年・ドル円・ユーロ円・金 CAPITALCOM:GOLD・銅・WTI・BTCJPY)→(#panel)大きい取引の組み合わせ→国の一覧(タップで詳細: 売り先・買い元・投資・為替)→投資の一覧→出典、その下に TradingView の相場一覧。プルダウンの切り替えはやめた(rWorld・rLive・rJP・rDom は使っていない)。
- 年のゲージ(#yrbar、地球儀の上、パネルの外): 線とヒート(貿易)の年を切りかえる。▶の再生は1秒で1年。投資の柱は2025年だけ。WORLD_TRADE.years に 2015・2020・2025 年。▶で順に再生。年を足すときは UN Comtrade で16か国×その年を1つずつ取る(1回に複数年はURLが長すぎて取れない)。
- ビットコイン・イーサリアムは bitFlyer の WebSocket(wss://ws.lightstream.bitflyer.com/json-rpc、lightning_ticker_BTC_JPY / ETH_JPY)でリアルタイム。カードの数字だけ書きかえて、上がったら緑・下がったら赤に光る。「今の動き」を離れたら切る。24時間の値動きは CoinGecko。
- 世界全体の線は、タイチの希望で「2つの国の組み合わせごとに1本」(行きと帰りを合計、太さ=金額、上位45組)。国を選んだときだけ、出る線(オレンジ)と入る線(緑)に分ける。
- 地球儀は暗すぎると見づらいので明るめ(海 #1d4f80、データのない国 #3c5574、国境 #9fb6d4)。勝手に回転しない(回転ボタンで回る)。
- 為替は Frankfurter の新しい住所 api.frankfurter.dev/v1(古い api.frankfurter.app は取れなくなった)。取れないときは open.er-api.com。
- sw.js はネットを先に見る(古い版が残って新しい版が見えない問題があったため)。
- 世界の貿易(WORLD_TRADE)は UN Comtrade の公開プレビュー API(キー不要)で、主要16か国の2025年の輸出を主な相手19か国・地域ごとに取ったもの。URLが長いと取れないので partnerCode は19+0(世界)にしぼる。同時にたくさん取ると失敗するので1つずつ。
- ヒートマップ: お金が集まる国ほど 暗い青→黄→赤 で塗り、少し盛り上げる(setHeat・hcol。金額は平方根でならす)。香港・シンガポールのように地図に形がない所は heatmaps の光で出す。国の形をタップするとその国へズーム(center)。
- 国境は world-atlas 110m(50m は iPhone で重くなるので使わない)。
- 相場の一覧は TradingView の無料ウィジェット(market-overview、showChart:false。スマホで見やすい縦の一覧。market-quotes は横に広い表でスマホだと見にくかった)。タブは「よく見る」(タイチの TradingView のウォッチリストと同じ銘柄)と「その他」。再描画で消えないよう #panel の外の #tv に置き、「今の動き」のときだけ出す。銘柄は data.js の LIVE.tv。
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

## 見た目
- ほかの自作アプリ(電圧降下など)のダークに合わせた濃いスレート。アクセントは青 #5aa2ff、出ていくお金=オレンジ #ff9f5a、入ってくるお金=緑 #4fd1a5。
- タイチの方針: ボタンの文言は短く、画面はむだに縦に長くしない、入力欄へ勝手に進まない。
