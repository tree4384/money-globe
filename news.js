/* 先端技術ウォッチ(アプリの中のニュース画面)。
   news.json(毎朝の定期チェックが更新)を読み、新聞の一面のように出す。下の切り替えバーの「ニュース」(#twl)で開き、右上の小さな点(.hubn)を押すたびに ニュース → 先端技術 → 週のまとめ → 日経平均VI → ニュース と進む。点で開いた3つの画面は、帯の下のタブ(NTABS)と左右のスワイプでも切り替えられる。下の切り替えバーは出したままで、ほかの行き先を押すと閉じる。 */
(() => {
const FIELDS=[["space","宇宙"],["defense","防衛"],["energy","エネルギー・電力網"],["ai","AI・エージェント"],["robotics","フィジカルAI・ロボット"],["datacenter","データセンター"],["semi","半導体・光電融合"],["quantum","量子"],["network","通信・IOWN・6G"],["xr","AR/AIグラス"],["security","サイバーセキュリティ"],["fintech","金融IT・決済・ID・暗号"],["digital","デジタル基盤・分散処理"],["emerging","新興技術"]];
const FL=Object.fromEntries(FIELDS), STAGES=["研究","試作・実証","商用化準備","商用化"], WD="日月火水木金土";
const A='stroke="#ff9f82"',B='stroke="#cfdcdc"';
const ART={
space:`<circle cx="60" cy="45" r="16" ${A}/><ellipse cx="60" cy="45" rx="46" ry="14" ${B} transform="rotate(-18 60 45)"/><rect x="92" y="20" width="10" height="8" ${A}/><path d="M86 24h6M102 24h6" ${A}/>`,
defense:`<path d="M60 10l32 12v22c0 18-14 30-32 36-18-6-32-18-32-36V22z" ${B}/><path d="M46 46l10 10 20-22" ${A}/>`,
energy:`<ellipse cx="60" cy="48" rx="44" ry="18" ${B}/><ellipse cx="60" cy="48" rx="26" ry="8" ${B}/><path d="M64 8L48 46h14l-6 36 20-44H62z" ${A}/>`,
ai:`<circle cx="20" cy="25" r="5" ${B}/><circle cx="20" cy="65" r="5" ${B}/><circle cx="60" cy="15" r="5" ${B}/><circle cx="60" cy="45" r="5" ${B}/><circle cx="60" cy="75" r="5" ${B}/><circle cx="100" cy="45" r="7" ${A}/><path d="M25 25l30-10M25 25l30 20M25 25l30 50M25 65l30-50M25 65l30-20M25 65l30 10M65 15l28 27M65 45h28M65 75l28-27" ${B} stroke-width="1.6"/>`,
robotics:`<path d="M20 80h40M40 80V60l22-26 26 10" ${B}/><circle cx="40" cy="60" r="5" ${A}/><circle cx="62" cy="34" r="5" ${A}/><path d="M88 44l12-8M88 44l10 12" ${A}/>`,
datacenter:`<rect x="18" y="10" width="36" height="70" rx="3" ${B}/><rect x="66" y="10" width="36" height="70" rx="3" ${B}/><path d="M26 24h20M26 38h20M26 52h20M74 24h20M74 38h20M74 52h20" ${B} stroke-width="2"/><path d="M28 68h4M76 68h4" ${A}/>`,
semi:`<rect x="34" y="19" width="52" height="52" rx="4" ${B}/><rect x="48" y="33" width="24" height="24" ${A}/><path d="M44 19V9M60 19V9M76 19V9M44 71v10M60 71v10M76 71v10M34 29H22M34 45H22M34 61H22M86 29h12M86 45h12M86 61h12" ${B}/>`,
quantum:`<ellipse cx="60" cy="45" rx="44" ry="14" ${B}/><ellipse cx="60" cy="45" rx="44" ry="14" ${B} transform="rotate(60 60 45)"/><ellipse cx="60" cy="45" rx="44" ry="14" ${B} transform="rotate(-60 60 45)"/><circle cx="60" cy="45" r="6" ${A}/>`,
network:`<path d="M60 36L44 84M60 36l16 48M50 66h20" ${B}/><circle cx="60" cy="32" r="5" ${A}/><path d="M44 18a22 22 0 0 0 0 28M76 18a22 22 0 0 1 0 28M34 8a36 36 0 0 0 0 48M86 8a36 36 0 0 1 0 48" ${A}/>`,
xr:`<rect x="14" y="32" width="38" height="26" rx="8" ${B}/><rect x="68" y="32" width="38" height="26" rx="8" ${B}/><path d="M52 42c5-4 11-4 16 0M14 40L6 34M106 40l8-6" ${B}/><path d="M22 46h14M76 46h14" ${A}/>`,
security:`<rect x="30" y="40" width="60" height="42" rx="5" ${B}/><path d="M42 40V28a18 18 0 0 1 36 0v12" ${B}/><circle cx="60" cy="58" r="5" ${A}/><path d="M60 63v8" ${A}/>`,
fintech:`<rect x="14" y="22" width="64" height="42" rx="5" ${B}/><path d="M14 34h64M24 52h18" ${B}/><circle cx="90" cy="58" r="16" ${A}/><path d="M85 52l5 7 5-7M84 60h12M90 59v9" ${A} stroke-width="2.2"/>`,
digital:`<circle cx="60" cy="20" r="6" ${A}/><circle cx="24" cy="66" r="6" ${B}/><circle cx="60" cy="72" r="6" ${B}/><circle cx="96" cy="66" r="6" ${B}/><path d="M57 25L28 61M60 26v40M63 25l29 36M30 66h24M66 70l24-3" ${B} stroke-width="2"/>`,
emerging:`<path d="M30 8c40 18 20 56 60 74M90 8C50 26 70 64 30 82" ${B}/><path d="M40 22h40M48 36h24M48 54h24M40 68h40" ${A} stroke-width="2.4"/>`};
const art=f=>`<svg viewBox="0 0 120 90" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ART[f]||ART.emerging}</svg>`;
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const url=u=>typeof u==="string"&&/^https:\/\//i.test(u)?u:null;
const arr=v=>Array.isArray(v)?v:[];
const fdate=d=>{const m=/^(\d{4})-(\d{2})-(\d{2})/.exec(d||"");if(!m)return esc(d||"");const t=new Date(+m[1],m[2]-1,+m[3]);return `${+m[2]}月${+m[3]}日(${WD[t.getDay()]})`};
const LS={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}}};
const N={items:[],updated:"",checked:null,field:LS.get("mg-nw-f")||"all",q:"",st:"idle",open:false};
/* 日経平均VIの予想(画面のいちばん上)。vi.json は GitHub Actions「日経平均VIの予想」が vi-data ブランチへ置く(予定は取引時間中15分ごとだが、実際に動くのは1日数回) */
const VI_URL="https://raw.githubusercontent.com/tree4384/money-globe/vi-data/vi.json";
const VI={data:null,st:"idle",at:0};
try{const c=JSON.parse(LS.get("mg-vi")||"null");if(c&&c.now)VI.data=c}catch(e){}

document.head.insertAdjacentHTML("beforeend",`<style id="nw-css">
/* ニュース側の画面は墨の帯(--hd)と紙の地。開いている間(html[data-nw])は、題名の帯と下の切り替えバーも同じ色にする(見た目の決まりは index.html の先頭の説明と同じ) */
html[data-nw],#nw,#hl{--hd:#2b363a;--bg:#12181a;--card:#1f282b;--card2:#2e3a3e;--line:#2c373a;--ink:#eff3f3;--sub:#a5b2b5;--pt:#7ed8d2;--opt:#12181a}
/* 題名の帯(header)と下の切り替えバー(#dock)の間に入れる。天気・映像・実況の入れ物(#pvid)と同じ位置の決め方(持ち主 2026-12-25「ニュースだけ下の切り替えボタンがなくなるから、他と揃えて」)。--hpx は題名の帯と同じ左右の余白 */
html[data-nw]{--hpx:var(--px)}
#nw,#hl{--px:16px;position:fixed;left:0;right:0;top:var(--pgt,0px);bottom:var(--pgb,0px);height:var(--pgh,auto);z-index:6;box-sizing:border-box;display:flex;flex-direction:column;color:var(--ink);background:var(--bg)}
@media(min-width:701px){#nw,#hl{--px:max(24px,env(safe-area-inset-left,0px),env(safe-area-inset-right,0px));bottom:0;height:auto}}
#nw[hidden],#hl[hidden]{display:none}
#nwb,#hlbd{position:relative;flex:1;margin-top:-1px;overflow-x:hidden;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:0 var(--px) 22px}
#nwb>*{max-width:1040px;margin-left:auto;margin-right:auto}#nwb>.hlt{max-width:none;margin-inline:calc(var(--px)*-1)}@media(min-width:760px){#nwb>.hlt{max-width:1040px;padding-inline:0;margin-inline:auto}}
/* 見出しの帯(下のふちが波) */
.nwhd{position:relative;margin:0 calc(var(--px)*-1)!important;max-width:none!important;padding:0 var(--hpx,var(--px)) 20px;background:var(--hd);color:#fff;box-shadow:0 -300px 0 0 var(--hd)}
.nwhd::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:10px;background:var(--bg);-webkit-mask:var(--wave) 0 0/48px 10px repeat-x;mask:var(--wave) 0 0/48px 10px repeat-x}
.nwhd h2.t{margin:0;font:400 27px/1.3 var(--title);outline:0;text-wrap:balance}.nwhd.lg h2.t{font-size:clamp(17px,calc((100vw - 114px)/14.3),21px);line-height:36px}.nwhd h2.t span{display:inline-block}.nwhd .up{margin:2px 0 0;font-size:12px;color:rgba(255,255,255,.78)}
/* 帯の1行目: 題名 … 点(.hubn) 更新マーク。更新マークの無い画面でも点の位置は同じ(.rfs が更新マークの分の空き) */
.nwhr{display:flex;align-items:flex-start;gap:10px;min-height:36px}.nwhr h2.t{flex:0 1 auto;min-width:0}.nwhr .up{align-self:center;margin:3px 0 0;white-space:nowrap;font-variant-numeric:tabular-nums}
.nwhr .rfs{flex:none;width:36px;margin-left:-10px}#hl .nwhr h2.t{flex:none}@media(max-width:359px){.nwhd h2.t{font-size:24px;line-height:36px}.nwhd.lg h2.t{line-height:26px}.nwhr{gap:6px}.nwhr .rfs,#hlrf{margin-left:-6px!important}.nwhr .up{font-size:11px}}
/* 次の画面へ進むボタン: だれも気にしない小さな点(持ち主 2026-12-25「秘密のボタンは右上の更新ボタンの左に誰もが気にしないマークを」)。文字・矢印・新しい印は付けない。押せる所は点より広い */
.hubn{position:relative;flex:none;width:36px;height:36px;margin-left:auto;padding:0;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent}.hubn::before{content:"";position:absolute;left:50%;top:50%;width:5px;height:5px;margin:-2.5px;border-radius:50%;background:#fff;opacity:.38}.hubn::after{content:"";position:absolute;inset:-5px 0 -5px -8px}.hubn:active::before{opacity:.8}
.vic{margin:16px 0 0}
.vic .vh{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:16px;font-weight:700}
.vic .vh small{font-weight:400;font-size:12px;color:var(--sub);white-space:nowrap}
.vic .vh small b{color:var(--in);font-weight:700}
.vig{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:10px 0;border-block:1px solid var(--line)}
.vig div{min-width:0;padding:12px 4px 12px 12px}.vig div:first-child{padding-left:0}.vig div+div{border-left:1px solid var(--line)}.vig span{display:block;font-size:11.5px;color:var(--sub);line-height:1.3;white-space:nowrap}
.vig b{display:block;font:800 26px/1.25 var(--num)}.vig b small{font-size:14px;margin-left:1px}
.vig .f b{color:var(--pt)}.vig .p b{color:var(--out)}
.vim{font-size:13.5px;margin:0 0 10px}.vim b{font:800 17px/1.3 var(--num)}
.vch{display:grid;grid-template-columns:auto minmax(0,1fr);grid-template-rows:120px auto;column-gap:7px;margin-top:4px}
.vya{display:flex;flex-direction:column;justify-content:space-between;font-size:10.5px;color:var(--sub);text-align:right;line-height:1;padding:0 0 1px;white-space:nowrap}
.vic svg{display:block;width:100%;height:120px}
.vxt{grid-column:2;font-size:10.5px;color:var(--sub);display:flex;justify-content:space-between;margin-top:4px}
.vin{font-size:13px;line-height:1.65;color:var(--sub);margin:0;padding:12px 14px;border-radius:14px;background:var(--card)}
.vic details.vinw{margin-top:10px}.vic details.vinw>summary{color:var(--ink);font-weight:700}
.vin b{color:var(--ink);font-weight:700}
.vil{display:flex;gap:12px;font-size:11.5px;color:var(--sub);margin-top:6px}.vil i{display:inline-block;width:14px;height:4px;border-radius:2px;margin-right:5px;vertical-align:2px}
.vic details{margin-top:4px}.vic dl{grid-template-columns:9em minmax(0,1fr);font-size:13px}
#nw .sec{display:flex;justify-content:space-between;align-items:baseline;margin:26px auto 0;padding-bottom:7px;border-bottom:1px solid var(--line);font-size:17px;font-weight:700}#nwpg>.sec:first-child{margin-top:12px!important}
#nw .sec small{font-size:12px;font-weight:400;color:var(--sub)}
.nwl{display:grid;gap:0;padding:14px 0 16px;border-bottom:1px solid var(--line)}
.nwa{position:relative;background:var(--hd);display:grid;place-items:center;aspect-ratio:16/9;max-height:34vh;width:100%;overflow:hidden;border-radius:14px}
.nwa svg{width:min(56%,320px);height:auto}
@media(max-width:759px){.nwa:not(:has(img)){aspect-ratio:auto;height:92px}.nwa:not(:has(img)) svg{height:64px;width:auto}}
.nwa img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:var(--card2)}
.nwa i{position:absolute;right:8px;bottom:8px;font-style:normal;font-size:11px;padding:2px 8px;border-radius:7px;background:rgba(0,0,0,.66);color:#fff}
.nwk{display:flex;flex-wrap:wrap;align-items:center;gap:3px 10px;font-size:12.5px;font-weight:700;margin-top:12px}
.nwk .f{color:var(--pt)}.nwk .u{background:var(--card2);color:var(--ink);padding:1px 8px;border-radius:7px;font-size:11.5px}
.nwl h3{margin:5px 0 7px;font-size:21px;line-height:1.42;font-weight:700;text-wrap:balance}
.nwl .s{margin:0 0 12px;font-size:15px;line-height:1.75}
.nwm{display:inline-block;margin:0 0 12px;font-size:12px;color:var(--sub)}
.nwm b{display:block;font-size:16px;line-height:1.5;color:var(--out)}
.nws{display:flex;gap:4px;margin:2px 0 12px;padding:0;list-style:none;font-size:11.5px;color:var(--sub)}
.nws li{flex:1;border-top:5px solid var(--card2);padding-top:4px}.nws li:first-child{border-top-left-radius:3px}.nws li.on{border-color:var(--pt);color:var(--ink);font-weight:700}
.nwo{display:flex;flex-wrap:wrap;gap:3px 12px;margin:0 0 6px;padding:0;list-style:none;font-size:13.5px}
.nwo span{color:var(--sub);margin-left:.3em;font-size:12px}.nwo .d{font-weight:700}
.nwg{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:0 28px}
.nwc{display:grid;grid-template-columns:64px minmax(0,1fr);gap:0 13px;padding:14px 0;border-bottom:1px solid var(--line);align-content:start}
.nwc .ic{width:64px;height:64px;border-radius:12px;overflow:hidden;background:var(--hd);display:grid;place-items:center;grid-row:span 3;position:relative}
.nwc .ic svg{width:46px;height:auto}.nwc .ic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.nwc .nwk{margin-top:0}
.nwc h4{margin:2px 0 4px;font-size:16px;line-height:1.5;font-weight:700}
.nwc p{margin:0;font-size:14px;line-height:1.65;color:var(--sub)}
#nw details{grid-column:1/-1}
#nw summary{cursor:pointer;list-style:none;font-size:13.5px;font-weight:700;color:var(--pt);min-height:44px;display:flex;align-items:center;width:max-content}
#nw summary::-webkit-details-marker{display:none}
#nw summary::after{content:"";width:7px;height:7px;margin-left:8px;border:solid currentColor;border-width:0 2px 2px 0;transform:translateY(-2px) rotate(45deg)}
#nw details[open]>summary::after{transform:translateY(2px) rotate(-135deg)}
#nw dl{display:grid;grid-template-columns:7em minmax(0,1fr);gap:6px 12px;margin:6px 0 0;font-size:14px}
#nw dt{color:var(--sub);font-size:12.5px}#nw dd{margin:0;overflow-wrap:anywhere}
#nw a{color:var(--pt)}
.nwr{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:7px;font-size:13.5px}.nwr li{overflow-wrap:anywhere}
.nwr em{font-style:normal;font-size:11.5px;color:var(--sub);background:var(--card2);padding:1px 7px;margin-right:6px;border-radius:6px}
.nwp{display:flex;gap:8px;overflow-x:auto;margin:12px 0 0}#nw .nwp a{flex:none;width:150px;font-size:11.5px;color:var(--sub);text-decoration:none}
.nwp img{display:block;width:150px;height:96px;object-fit:cover;border-radius:10px;background:var(--card2);margin-bottom:4px}
details.nwx{border-bottom:1px solid var(--line);padding:7px 0}
#nw details.nwx>summary{display:block;width:auto;color:var(--ink);font-weight:400;min-height:0;padding:5px 0}
#nw details.nwx>summary::after{display:none}
details.nwx>summary .k{display:block;font-size:12px;color:var(--pt);font-weight:700}
details.nwx>summary .h{display:block;font-weight:600;font-size:15px;line-height:1.5}
details.nwx .s{margin:6px 0 8px;font-size:14.5px}
.nwf{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;margin-top:26px}
.nwch,.wkw{display:flex;gap:7px;overflow-x:auto;margin-inline:calc(var(--px)*-1);padding:0 var(--px);scrollbar-width:none}.nwch::-webkit-scrollbar,.wkw::-webkit-scrollbar{display:none}
.nwch button,.wkw button{flex:none;min-height:42px;padding:0 15px;border-radius:21px;background:var(--card);color:var(--ink);font-size:13.5px;font-weight:600}
.nwch button span{font-weight:400;color:var(--sub);margin-left:5px;font-size:12px}
.nwch button[aria-pressed=true],.wkw button[aria-pressed=true]{background:var(--pt);color:var(--opt)}.nwch button[aria-pressed=true] span{color:inherit}
#nwq{width:100%;height:46px;font:inherit;font-size:16px;padding:0 17px;border-radius:23px;border:2px solid transparent;background:var(--card);color:var(--ink);outline:0;-webkit-appearance:none;appearance:none}#nwq:focus{border-color:var(--acc)}#nwq::placeholder{color:var(--sub);opacity:1}
.nwmsg{padding:34px 0;color:var(--sub)}.nwmsg b{display:block;color:var(--ink)}
/* 鍵の画面 */
.lk{padding:min(12vh,96px) 0 40px;text-align:center}
.lk p{margin:0;font-size:16px;font-weight:600}.lk form{display:flex;gap:8px;max-width:360px;margin:18px auto 0}.lk input{flex:1;min-width:0;height:52px;padding:0 20px;border-radius:26px;border:2px solid transparent;background:var(--card);color:var(--ink);font-size:20px;letter-spacing:.2em;outline:0;-webkit-appearance:none;appearance:none}.lk input:focus{border-color:var(--acc)}.lk button{flex:none;height:52px;padding:0 24px;border-radius:26px;background:var(--acc);color:var(--on-acc);font-weight:700;font-size:16px}.lk .lke{min-height:1.5em;margin-top:12px;color:var(--ng);font-size:14px}
.nwft{margin:24px 0 0;font-size:12px;line-height:1.7;color:var(--sub)}
@media(min-width:760px){#nw,#hl{--px:max(24px,env(safe-area-inset-left,0px),env(safe-area-inset-right,0px))}#hlbd>*:not(.nwhd):not(.hlq){max-width:1040px;margin-left:auto;margin-right:auto}#hlbd>.hlt{padding-inline:0}#nwb,#hlbd{background:var(--bg)}}
@keyframes ptrs{to{transform:rotate(360deg)}}
/* 今週のAI・ガジェット・展示会 */
#nwpg>.wkw{margin-top:8px}.wki{margin:12px 0 0;font-size:15px;line-height:1.75}.wkn{margin:9px 0 0;font-size:13px;color:var(--sub)}
.wkb{margin-top:16px}.wkb h4{display:flex;justify-content:space-between;gap:8px;align-items:baseline;margin:0;font-size:14px}.wkb h4 small{font-weight:400;color:var(--sub);font-size:11px;white-space:nowrap}
.wkb ol{list-style:none;margin:4px 0 0;padding:0}.wkb li{display:flex;align-items:center;gap:12px;padding:8px 0;border-bottom:1px solid var(--line);font-size:14.5px}.wkb .rk{flex:none;width:20px;white-space:nowrap;text-align:center;font:800 17px/1 var(--num);color:var(--sub)}.wkb li:first-child .rk{color:var(--acc);font-size:22px}.wkb .md{flex:1;min-width:0;display:flex;flex-direction:column}.wkb .md b{font-weight:600;overflow-wrap:anywhere}.wkb .md small,.wkg small,.wke small{color:var(--sub);font-size:12px}.wkb .sc{flex:none;font:800 14px/1 var(--num);color:var(--ink)}
.wkg,.wke{display:flex;flex-direction:column;gap:2px;padding:12px 0;border-bottom:1px solid var(--line);font-size:15px}.wkg p{margin:4px 0 0;font-size:13.5px;line-height:1.6}.wkg b,.wke b{overflow-wrap:anywhere;font-weight:600}
.wke .tg{align-self:flex-start;padding:1px 8px;border-radius:7px;background:var(--acc);color:var(--on-acc);font-size:11px;font-weight:700}
#nw .wkb a,#nw .wkg a,#nw .wke a,#nw .wks a{color:var(--ink);text-decoration:underline;text-decoration-color:var(--pt);text-decoration-thickness:1.5px;text-underline-offset:4px}.wkb a:active,.wkg a:active,.wke a:active{opacity:.6}
.wks{margin-top:16px;font-size:12px;color:var(--sub)}.wks ul{margin:6px 0 0;padding-left:18px}.wks li{margin:5px 0;overflow-wrap:anywhere}
.wkgi{display:grid;grid-template-columns:minmax(0,1fr) 100px;gap:14px;align-items:start}.wkgi>div>b,.wkgi>div>small{display:block}.wkp{width:100px;height:76px;margin-top:3px;border-radius:12px;overflow:hidden;position:relative;background:var(--hd) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 96 72'%3E%3Crect x='30' y='14' width='22' height='40' rx='4' fill='none' stroke='%23ffffff' stroke-opacity='.7' stroke-width='2.4'/%3E%3Ccircle cx='41' cy='48' r='2' fill='%23ffffff' fill-opacity='.7'/%3E%3Crect x='56' y='30' width='14' height='20' rx='3' fill='none' stroke='%23ff8463' stroke-width='2.4'/%3E%3C/svg%3E") center/100% no-repeat}.wkp img{width:100%;height:100%;object-fit:cover;display:block;position:relative;background:#fff}
.wkeg{display:flex;align-items:center;gap:6px}.wkeg:empty{display:none}.wke small.wkgn{font-size:11.5px;font-weight:700;color:var(--pt)}
@media(min-width:760px){.nwl{grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px;align-items:start}.nwl .nwa{aspect-ratio:4/3;max-height:none}.nwl .nwk{margin-top:0}}
@media(max-width:480px){#nw dl{grid-template-columns:minmax(0,1fr);gap:0}#nw dd{margin-bottom:8px}}
</style><style class="ltc" media="${window.mgT?mgT.media():"(prefers-color-scheme: light)"}">html[data-nw],#nw,#hl{--hd:#17282d;--bg:#fff;--card:#eef3f3;--card2:#dde6e6;--line:#d5dfdf;--ink:#10232a;--sub:#526469;--pt:#0b6a78;--opt:#fff}</style><style>
@media(max-width:374px){.vig span{white-space:normal}.vig div{display:flex;flex-direction:column}.vig span{margin-bottom:auto}.wkb h4{flex-wrap:wrap}}.vil{flex-wrap:wrap}.vil span{white-space:nowrap}
</style>`);
document.body.insertAdjacentHTML("beforeend",`<div id="nw" role="region" aria-labelledby="nwt" hidden><div id="nwb"></div></div>`);
const $=i=>document.getElementById(i), body=$("nwb"), btn=$("twl"), wdock=$("twl");
const HUBN='<button type="button" class="hubn" aria-label="次の画面"></button>',HUB=HUBN+'<span class="rfs"></span>';
/* ニュースの画面を開いている間の印(html の data-nw)。色・下の切り替えバーの選んでいる所・うしろの画面を触れなくする処理は index.html の MG_PG が受け持つ */
function nwMode(on){const d=document.documentElement;on?d.setAttribute("data-nw",""):d.removeAttribute("data-nw");d.style.overflow=on?"hidden":"";/* 戻る操作では、上に開いた要望も一緒に閉じる(書きかけは残る) */if(!on){const y=$("ybDlg");if(y&&y.open)y.close()}if(window.MG_PG)MG_PG()}


const img=(it,cls)=>{const x=arr(it.images).find(m=>m&&url(m.url));return x?`<img src="${esc(url(x.url))}" alt="${esc(x.caption||"")}" loading="lazy" referrerpolicy="no-referrer" onerror="var n=this.nextElementSibling;if(n&&n.tagName==='I')n.remove();this.remove()">${cls?`<i>${esc(x.kind||"種別不明")}</i>`:""}`:""};
const kick=it=>`<div class="nwk"><span class="f">${esc(FL[it.field]||it.field||"その他")}</span>${it.followUpOf?'<span class="u">続報</span>':""}</div>`;
const steps=it=>{const i=STAGES.indexOf(it.stage);return i<0?"":`<ol class="nws" aria-label="段階 ${esc(it.stage)}">${STAGES.map((s,k)=>`<li class="${k<=i?"on":""}">${s}</li>`).join("")}</ol>`};
const orgs=it=>{const o=arr(it.orgs).filter(x=>x&&x.name);return o.length?`<ul class="nwo">${o.map(x=>`<li class="${x.role==="直接"?"d":""}">${esc(x.name)}${x.ticker?`<span>${esc(x.ticker)}</span>`:""}${x.role?`<span>${esc(x.role)}</span>`:""}</li>`).join("")}</ul>`:""};
const detail=it=>{
 const rows=[["新しい点",it.novelty],["従来との違い",it.diff],["実用化時期",it.timeline],["金額",it.money],["競合",it.competitors],["日本への影響",it.japan]].filter(r=>r[1]);
 const ph=arr(it.images).filter(m=>m&&url(m.url)).map(m=>`<a href="${esc(url(m.source)||url(m.url))}" target="_blank" rel="noopener"><img src="${esc(url(m.url))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">${esc(m.kind||"種別不明")} ${esc(m.caption||"")}</a>`).join("");
 const sr=arr(it.sources).filter(Boolean).map(s=>{const u=url(s.url),t=esc(s.title||s.url||"出典");return `<li>${s.type?`<em>${esc(s.type)}</em>`:""}${u?`<a href="${esc(u)}" target="_blank" rel="noopener">${t}</a>`:t}</li>`}).join("");
 return `${rows.length?`<dl>${rows.map(r=>`<dt>${r[0]}</dt><dd>${esc(r[1])}</dd>`).join("")}</dl>`:""}${ph?`<div class="nwp">${ph}</div>`:""}${sr?`<ul class="nwr">${sr}</ul>`:""}`;
};
const NOMN=/^((?:[^\d、。(（]{1,8}?は?)?(?:未公表|非公表|非公開|不明)|なし|該当なし|発表に記載なし|[—\-])$/; // 金額が無いときの書き方(「契約額は未公表」なども)。一面の大きい金額には出さない
const leadH=it=>`<article class="nwl"><div class="nwa">${art(it.field)}${img(it,1)}</div><div>${kick(it)}<h3>${esc(it.title)}</h3>${it.summary?`<p class="s">${esc(it.summary)}</p>`:""}${it.money&&!NOMN.test(String(it.money).trim())?`<p class="nwm">金額<b>${esc(it.money)}</b></p>`:""}${steps(it)}${orgs(it)}<details><summary>詳しく読む</summary>${detail(it)}</details></div></article>`;
const cardH=it=>`<article class="nwc"><div class="ic">${art(it.field)}${img(it)}</div>${kick(it)}<h4>${esc(it.title)}</h4>${it.summary?`<p>${esc(it.summary)}</p>`:""}<details><summary>詳しく読む</summary>${steps(it)}${orgs(it)}${detail(it)}</details></article>`;
const rowH=it=>`<details class="nwx"><summary><span class="k">${esc(FL[it.field]||it.field||"その他")}${it.followUpOf?"・続報":""}</span><span class="h">${esc(it.title)}</span></summary>${it.summary?`<p class="s">${esc(it.summary)}</p>`:""}${steps(it)}${orgs(it)}${detail(it)}</details>`;
const byDay=l=>{const g={},o=[];for(const it of l){const d=it.date||"";if(!g[d]){g[d]=[];o.push(d)}g[d].push(it)}o.sort((a,b)=>a<b?1:a>b?-1:0);for(const d of o)g[d].sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);return o.map(d=>[d,g[d]])};
const match=it=>{if(N.field!=="all"&&it.field!==N.field)return false;if(!N.q)return true;const h=[it.title,it.summary,it.novelty,it.competitors,it.japan,...arr(it.orgs).map(o=>(o?.name||"")+" "+(o?.ticker||""))].join(" ").toLowerCase();return N.q.toLowerCase().split(/\s+/).every(w=>!w||h.includes(w))};

function viH(){
 const j=VI.data,n=j&&j.now;
 if(!n)return `<section class="vic" aria-label="日経平均VIの予想"><div class="vh">日経平均VIの予想<small>${VI.st==="err"?"取得できません":"読み込み中…"}</small></div></section>`;
 const f=(v,d=1)=>Number.isFinite(v)?v.toFixed(d):"—", sg=v=>Number.isFinite(v)?(v>=0?"+":"−")+Math.abs(v).toFixed(1):"—";
 const t=new Date(n.at), hm=isNaN(t)?"":`${t.getMonth()+1}/${t.getDate()}${n.at.length>10?` ${String(t.getHours()).padStart(2,"0")}:${String(t.getMinutes()).padStart(2,"0")}`:""}`;
 const yen=Number.isFinite(n.n225)&&Number.isFinite(n.move)?Math.round(n.n225*n.move/100/10)*10:null;
 const H=(j.hist||[]).filter(h=>Number.isFinite(h.fc));let sv="";
 if(H.length>5){
  const vs=H.flatMap(h=>[h.fc,h.rv]).filter(Number.isFinite),lo=Math.floor(Math.min(...vs)-1),hi=Math.ceil(Math.max(...vs)+1),W=300,Ht=84,mid=Math.round((lo+hi)/2);
  const X=i=>(i/(H.length-1)*W).toFixed(1),Y=v=>(Ht-2-(v-lo)/(hi-lo||1)*(Ht-4)).toFixed(1);
  const ln=k=>{let d="",on=false;H.forEach((h,i)=>{if(Number.isFinite(h[k])){d+=(on?"L":"M")+X(i)+" "+Y(h[k]);on=true}else on=false});return d};
  const md=d=>{const m=/^\d{4}-(\d\d)-(\d\d)/.exec(d||"");return m?`${+m[1]}/${+m[2]}`:""},gl=v=>`<line x1="0" x2="${W}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)" stroke-width="1" vector-effect="non-scaling-stroke"/>`;
  sv=`<div class="vch"><div class="vya" aria-hidden="true"><span>${hi}%</span><span>${mid}%</span><span>${lo}%</span></div><svg viewBox="0 0 ${W} ${Ht}" preserveAspectRatio="none" role="img" aria-label="直近60営業日の予想変動率と実際の変動率(縦軸 ${lo}〜${hi}%、横軸 ${md(H[0].d)}〜${md(H[H.length-1].d)})">${gl(hi)}${gl(mid)}${gl(lo)}<path d="${ln("fc")}" fill="none" stroke="var(--pt)" stroke-width="2.4" vector-effect="non-scaling-stroke"/><path d="${ln("rv")}" fill="none" stroke="var(--out)" stroke-width="2.4" vector-effect="non-scaling-stroke"/></svg><div class="vxt" aria-hidden="true"><span>${md(H[0].d)}</span><span>${md(H[Math.floor((H.length-1)/2)].d)}</span><span>${md(H[H.length-1].d)}</span></div></div><div class="vil"><span><i style="background:var(--pt)"></i>予想</span><span><i style="background:var(--out)"></i>実際(22営業日後に確定)</span><span style="margin-left:auto">縦:変動率 横:日付</span></div>`;
 }
 const m=j.model||{},b=(m.b||[]).map(v=>f(v,3)),o=m.oos||{},sc=o.score||{},rc=o.recent||{};
 const fx={har:`${b[0]} + ${b[1]}×VI + ${b[2]}×前日 + ${b[3]}×直近1週 + ${b[4]}×直近1か月`,loghar:`exp(${b[0]} + ${b[1]}×ln VI + ${b[2]}×ln(前日+1) + ${b[3]}×ln 直近1週 + ${b[4]}×ln 直近1か月)`,mix:`${b[0]}×VI + ${b[1]}×直近1か月`,scale:`${b[0]}×VI`,vi:"VI"}[m.kind]||"—";
 const er=x=>`本方式 ${f(x[m.kind],2)} / VIそのまま ${f(x.vi,2)}`;
 return `<section class="vic" aria-label="日経平均VIの予想"><div class="vh">日経平均VIの予想<small>${n.mode==="live"&&viNow(n.at)?"<b>取引中</b> ":""}${hm}${n.mode==="live"?" 時点":" 終値"}</small></div>
<div class="vig"><div><span>日経平均VI</span><b>${f(n.vi,2)}</b></div><div class="f"><span>予想変動率<span style="display:inline-block">(1か月)</span></span><b>${f(n.fc)}<small>%</small></b></div><div class="p"><span>差(VI − 予想)</span><b>${sg(n.prem)}</b></div></div>
<p class="vim">1か月の予想変動幅 <b>±${f(n.move)}%</b>${yen!=null?`(日経平均で約 ±${yen.toLocaleString("ja-JP")}円)`:""}</p>${sv}
<details class="vinw"${(()=>{try{return localStorage.getItem("mg-vi-help")==="0"?"":" open"}catch(e){return " open"}})()} ontoggle="try{localStorage.setItem('mg-vi-help',this.open?'1':'0')}catch(e){}"><summary>数字とグラフの見かた</summary><p class="vin">・<b>日経平均VI</b>: 市場(オプションの値段)が見込む、この先1か月の値動きの大きさ。年率の%で、数字が大きいほど荒れる見込みです(目安: 20%前後で平常、30%を超えると荒れ気味)。<br>・<b>予想変動率</b>: 過去のデータから、このアプリが計算した同じ期間の見込み(年率%)。<br>・<b>差</b>: VI − 予想。<b>プラス</b>なら市場の見込みがこのアプリの予想より大きい、<b>マイナス</b>なら小さい。${m.kind==="scale"&&Number.isFinite((m.b||[])[0])?`今の式はVIに決まった割合をかけるだけなので、差はいつもVIの約${Math.round((1-m.b[0])*100)}%になります(不安の強さの目安にはなりません)。`:m.kind==="vi"?"今の式はVIそのままなので、差はいつも0です。":""}<br>・<b>予想変動幅</b>: 予想変動率を1か月分に直した値(÷√12)。日経平均がこの幅に収まる確率はおよそ7割の目安です。<br>・<b>グラフ</b>: 縦軸が変動率(年率%)、横軸が日付(直近60営業日)。「予想」の線は、今の式をその日の数字に当てはめた計算値です(その日に出した予想の記録ではありません)。「実際」の線は、その後22営業日で実際に動いた大きさで、答えが出るまでの直近1か月は線がありません。2本が近いほど、式が実際の動きに合っています。</p></details>
<details><summary>計算のしかた</summary><dl><dt>方式</dt><dd>${esc(m.name||"")}</dd><dt>予想の式(年率%)</dt><dd>${fx}</dd><dt>推定の期間</dt><dd>${esc(m.from||"")}〜${esc(m.to||"")}(${m.n||"—"}営業日)</dd><dt>検証の誤差(%pt)</dt><dd>${esc(o.from||"")}以降: ${er(sc)}<br>直近1年: ${er(rc)}</dd><dt>直近の実際の変動率</dt><dd>1週 ${f(n.rv_w)}% / 1か月 ${f(n.rv_m)}%</dd><dt>出典</dt><dd>${esc(j.src||"")}。予想は過去の関係にもとづく計算であり、将来の値動きを保証するものではありません。</dd></dl></details></section>`;
}
let viLoading=null;
function viLoad(){
 if(viLoading)return viLoading;
 if(!VI.data)VI.st="load";
 viLoading=fetch(VI_URL+"?t="+Math.floor(Date.now()/120000),{cache:"no-cache"}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{if(!j||!j.now)throw 0;VI.data=j;VI.st="ok";VI.at=Date.now();LS.set("mg-vi",JSON.stringify(j))}).catch(()=>{VI.st="err"}).finally(()=>{viLoading=null;const e=document.querySelector("#nwb .vic");if(N.open&&e)e.outerHTML=viH()});
 return viLoading;
}
/* 取引時間中(平日 日本時間 9:00〜15:50)は画面を開いているあいだ3分ごとに読み直す */
/* 「取引中」の札: その値が今日のもので、今が 9:00〜15:30 のときだけ */
const viNow=at=>{const t=new Date(Date.now()+9*3600e3),m=t.getUTCHours()*60+t.getUTCMinutes();return String(at||"").slice(0,10)===t.toISOString().slice(0,10)&&m>=540&&m<930};
const mktOpen=()=>{const t=new Date(Date.now()+9*3600e3),d=t.getUTCDay(),m=t.getUTCHours()*60+t.getUTCMinutes();return d>0&&d<6&&m>=540&&m<=950};
setInterval(()=>{if(N.open&&!document.hidden&&mktOpen())viLoad()},180000);
function backH(){
 const fil=N.field!=="all"||N.q, days=byDay(N.items.filter(match)), show=fil?days:days.slice(1);
 if(!show.length)return fil?'<div class="nwmsg"><b>該当する記事はありません</b>分野か検索語を変えてください。</div>':"";
 return show.map(([d,l])=>`<h3 class="sec">${fdate(d)}<small>${l.length}件</small></h3>${l.map(rowH).join("")}`).join("");
}
function chipsH(){
 const c={};for(const it of N.items)c[it.field]=(c[it.field]||0)+1;
 if(N.field!=="all"&&!c[N.field])N.field="all";
 return [["all","すべて",N.items.length],...FIELDS.filter(x=>c[x[0]]).map(x=>[x[0],x[1],c[x[0]]])].map(([k,l,n])=>`<button type="button" data-f="${k}" aria-pressed="${N.field===k}">${esc(l)}<span>${n}</span></button>`).join("");
}
// VIM: 日経平均VIだけのページ(2026-12-20 持ち主の希望で、先端技術ウォッチの上から別のページに分けた)
let VIM=false;
/* 鍵(持ち主の希望 2026-12-22「この画面(今週のAI)と次の日経VIはパスワードを解除したら見れるように」): 文字のままは置かず、SHA-256 の値だけ。
   先端技術ウォッチ・今週のAI・日経平均VI(この #nw の3つの画面)すべてに鍵(持ち主 2026-12-23「先端技術ウォッチも同じように」)。
   一度解除したら、アプリを消すまで解除のまま(持ち主 2026-12-23「アプリを消すまでは解除状態に」。localStorage mg-lk に LK_H を残す)。 */
const LK_H="9cb16c840902df8bfba914d190330f50f59cab0fbde6cdfddfaed48acd282459";
function lkOK(){return LS.get("mg-lk")===LK_H}
/* 案内は「6桁」と出すが、受け付けるのは決めた4桁だけ(持ち主の希望 2026-12-22)。鍵の画面には題名を出さない(持ち主 2026-12-22「ここの題名もなくそう」。見出しは読み上げとフォーカスのためだけ、画面には見えない) */
function lkH(){return `<div class="nwhd"><div class="nwhr"><h2 id="nwt" tabindex="-1" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap">パスワード</h2>${HUB}</div></div><div class="lk"><p>6桁のパスワードを入力してください</p><form id="lkf" autocomplete="off"><input id="lkp" type="password" inputmode="numeric" autocomplete="off" maxlength="20" aria-label="パスワード"><button type="submit">解除</button></form><p class="lke" id="lke" role="alert"></p></div>`}
body.addEventListener("submit",e=>{if(e.target.id!=="lkf")return;e.preventDefault();const v=($("lkp")||{}).value||"",er=t=>{const x=$("lke");if(x)x.textContent=t};
 if(!(window.crypto&&crypto.subtle)){er("このブラウザでは解除できません");return}
 crypto.subtle.digest("SHA-256",new TextEncoder().encode("mg-lock:"+v.trim())).then(b=>{const h=[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,"0")).join("");
  if(h!==LK_H){er("パスワードが違います");const i=$("lkp");if(i){i.value="";i.focus()}return}LS.set("mg-lk",LK_H);render();body.scrollTop=0}).catch(()=>er("解除できませんでした"))});
/* 先端技術・今週のAI・日経平均VI の切り替え(持ち主「この秘密のアレで開くやつ、タブで変えれるようにしたい」2026-12-25)。ニュースの分類と同じ形(.hlt)で、帯のすぐ下に置く。
   押すか、下(#nwpg)を左右に払うと、となりの画面へ。鍵の画面には出さない。右上の点(.hubn)は今までどおり順に進む */
const NTABS=[["tw","先端技術"],["wk","今週のAI"],["vi","日経平均VI"]],NSW={on:false,pend:false};
const nwStkY=()=>hlStkY(body),nwStk=()=>hlStk(body);
function nwTabs(){const hd=body.querySelector(".nwhd");if(!hd)return;const t=document.createElement("div"),pg=document.createElement("div");t.className="hlt";t.setAttribute("role","group");t.setAttribute("aria-label","画面の切り替え");
 t.innerHTML=NTABS.map(([k,l])=>`<button type="button" data-h="${k}" aria-pressed="${HCUR===k}">${l}</button>`).join("");pg.id="nwpg";while(hd.nextSibling)pg.appendChild(hd.nextSibling);body.append(t,pg);nwStk()}
const nwSet=k=>{hubSet(k);VIM=k==="vi";W.on=k==="wk";if(VIM&&Date.now()-VI.at>60000)viLoad()};
body.addEventListener("click",e=>{const b=e.target.closest(".hlt button");if(!b||NSW.on)return;const k=b.dataset.h;if(k===HCUR){body.scrollTop=0;return}
 const y=body.scrollTop;nwSet(k);render();body.scrollTop=Math.min(y,nwStkY());if(!e.detail)body.querySelector(`.hlt [data-h="${k}"]`)?.focus({preventScroll:true})});
body.addEventListener("scroll",()=>nwStk(),{passive:true});
function render(force){if(NSW.on&&!force){NSW.pend=true;return}render0();if(lkOK())nwTabs()}
function render0(){
 if(!lkOK()){body.innerHTML=lkH();return}
 if(VIM){body.innerHTML=`<div class="nwhd"><div class="nwhr"><h2 class="t" id="nwt" tabindex="-1">日経平均VI</h2>${HUB}</div><p class="up">日経平均の予想変動率(平日に1日数回、自動で更新)</p></div>`+viH();return}
 if(W.on){body.innerHTML=wkH();return}
 const hm=v=>{const t=new Date(v);return isNaN(t)?"":`${t.getMonth()+1}/${t.getDate()} ${String(t.getHours()).padStart(2,"0")}:${String(t.getMinutes()).padStart(2,"0")}`};
 const up=N.checked&&hm(N.checked.at)?`${hm(N.checked.at)} 更新 ・ ${N.checked.count>0?N.checked.count+"件を追加":"新しい記事なし"}`:N.updated&&hm(N.updated)?`${hm(N.updated)} 更新`:"";
 let h=`<div class="nwhd"><div class="nwhr"><h2 class="t" id="nwt" tabindex="-1">先端技術ウォッチ</h2>${HUB}</div><p class="up">${up||"毎朝の定期チェックが記録した先端技術のニュース"}</p></div>`;
 if(!N.items.length){h+=N.st==="err"?'<div class="nwmsg"><b>現在、ニュースを取得できません</b>接続が回復すると自動で読み込みます。</div>':N.st==="load"?'<div class="nwmsg">読み込み中…</div>':'<div class="nwmsg"><b>まだ記事はありません</b></div>';body.innerHTML=h;return}
 const [d,l]=byDay(N.items)[0], rest=l.slice(1);
 h+=`<h3 class="sec">${fdate(d)}の一面<small>${l.length}件</small></h3>${leadH(l[0])}${XROW}${rest.length?`<div class="nwg">${rest.map(cardH).join("")}</div>`:""}`;
 h+=`<div class="nwf"><div class="nwch" role="group" aria-label="分野で絞り込む">${chipsH()}</div><input type="search" id="nwq" placeholder="企業名・技術名で検索" aria-label="企業名・技術名で検索" value="${esc(N.q)}"></div><div id="nwback">${backH()}</div><p class="nwft">記事は毎朝の定期チェックが重要な新情報のあった日だけ追加します。写真と出典は掲載元のものです。</p>`;
 body.innerHTML=h;
}
/* X の話題への入口の行(主要のニュースと先端技術の両方に出す。持ち主「X の話題は先端でもある」2026-12-20) */
/* X の行は X そのものを開く(持ち主「話題を開くと Yahoo に行くんかい」2026-12-20)。
   持ち主「アプリを変えないで行ける? ウェブ版とか」→ data-app を付けず、ほかの外のリンクと同じく、ホーム画面のアプリでは上に重なる画面でウェブ版の X を開く(X のアプリへは移らない。初めの1回はその画面で X にログイン)。
   ログインなしで見たい人のために、下に小さく Yahoo!リアルタイム検索も残す */
const XROW="";
let loading=null;
function load(){
 if(loading)return loading;
 if(!N.items.length)N.st="load";
 loading=fetch("news.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{N.items=arr(j.items).filter(x=>x&&x.title&&x.date);N.updated=j.updated||"";N.checked=j.checked&&typeof j.checked==="object"?j.checked:null;N.st="ok"}).catch(()=>{N.st="err"}).finally(()=>{loading=null;if(N.open)render()});
 return loading;
}
/* 自分で履歴を1つ戻した知らせ(popstate)は少し遅れて届く。その間にもう一度開いたニュースを閉じないように見分ける */
let BKT=0;const goBack=()=>{BKT=Date.now();try{history.back()}catch(e){}},ownBack=()=>Date.now()-BKT<500;
let lastY=0,from=btn;
/* 履歴: ほかの画面から開いたときだけ1つ増やす(戻る操作で元の画面へ)。ニュースの中の切り替えは印を書きかえるだけ。
   アプリを開いて最初に出たニュース(履歴を増やしていない)には印を付けない(印があると、閉じるときに履歴を戻してアプリの外へ出てしまう) */
function hst(k,sw){try{const s=history.state;if(!sw)history.pushState({[k]:1},"");else if(s&&(s.hl||s.nw))history.replaceState({[k]:1},"")}catch(e){}}
// wk=true: 週のまとめで開く。sw: ニュースの画面から切り替えたとき {y}(履歴は増やさず、閉じたら最初の画面の元の位置へ)
function open(wk,sw,vi){
 VIM=!!vi&&!wk;wkMode(!!wk);wkLoad();
 N.open=true;if(sw){lastY=sw.y}else{lastY=scrollY}from=wdock;hubSet(wk?"wk":VIM?"vi":"tw");
 $("nw").hidden=false;nwMode(true);render();body.scrollTop=0;
 load();
 if(Date.now()-VI.at>60000)viLoad();
 hst("nw",sw);
 $("nwt")?.focus?.({preventScroll:true});
}
function close(fromPop,tab){if(!N.open)return;N.open=false;$("nw").hidden=true;nwMode(false);scrollTo(0,lastY);if(!tab)from.focus({preventScroll:true});if(!fromPop&&history.state&&history.state.nw)goBack()}
/* 開いているときにもう一度「ニュース」: 見出しならいちばん上へ、先端技術などからは見出しへ戻る */
wdock.addEventListener("click",e=>{e.preventDefault();if(H.open){hb.scrollTop=0;return}if(N.open){hubGo("hl");return}hlOpen()});
// 3つの切り替え: 押した画面へ(履歴は増やさない。閉じたら最初の画面の元の位置へ)。下の「ニュース」はいつも見出しから開く
/* 小さな点(.hubn)の順: ニュース → 先端技術 → AI・ガジェット → 日経平均VI → ニュース(持ち主の希望 2026-12-20) */
const HNX={hl:"tw",tw:"wk",wk:"vi",vi:"hl"};let HCUR="hl";
function hubSet(v){HCUR=v}
function hubGo(v){
 if(v==="hl"){if(H.open)return;if(N.open){N.open=false;$("nw").hidden=true;hlOpen({y:lastY})}return}
 if(H.open){hlKeep();H.open=false;$("hl").hidden=true;$("hl").style.display="none";open(v==="wk",{y:hlY},v==="vi");return}
 if(N.open&&v!==HCUR){hubSet(v);VIM=v==="vi";wkMode(v==="wk");if(VIM&&Date.now()-VI.at>60000)viLoad()}
}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest(".hubn");if(b)hubGo(HNX[HCUR])});
/* 週1回(月曜の朝)の「AI性能ランキング・最新ガジェット・展示会」。weekly.json(月曜の定期チェックが更新)を読み、
   ニュースの画面の右上の点(.hubn)で進んで開く。 */
const W={on:false,st:"",weeks:[],i:0,loading:null};
const wbtn=wdock;
function wkDate(d){const m=/^(\d{4})-(\d{2})-(\d{2})/.exec(d||"");if(!m)return esc(d);const t=new Date(+m[1],m[2]-1,+m[3]);return `${+m[2]}/${+m[3]}(${WD[t.getDay()]})`}
function wkA(t,u){const h=url(u);return h?`<a href="${esc(h)}" target="_blank" rel="noopener">${esc(t)}</a>`:esc(t)}
function wkLoad(){
 if(W.loading)return W.loading;
 if(!W.weeks.length)W.st="load";
 W.loading=fetch("weekly.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{W.weeks=arr(j.weeks).filter(x=>x&&x.date).sort((a,b)=>a.date<b.date?1:-1);if(W.i>=W.weeks.length)W.i=0;W.st="ok"}).catch(()=>{W.st=W.weeks.length?"ok":"err"}).finally(()=>{W.loading=null;if(N.open&&W.on)render()});
 return W.loading;
}
function wkMode(on){W.on=on;if(N.open){render();body.scrollTop=0;$("nwt")?.focus?.({preventScroll:true})}}
function wkH(){
 let h=`<div class="nwhd lg"><div class="nwhr"><h2 class="t" id="nwt" tabindex="-1"><span>今週のAI・</span><span>ガジェット・</span><span>展示会</span></h2>${HUB}</div>`;
 const w=W.weeks[W.i];
 if(!w){h+=`<p class="up">毎週月曜の朝に更新</p></div>`+(W.st==="err"?'<div class="nwmsg"><b>現在、取得できません</b>接続が回復すると自動で読み込みます。</div>':W.st==="load"?'<div class="nwmsg">読み込み中…</div>':'<div class="nwmsg"><b>まだありません</b></div>');return h}
 h+=`<p class="up">${wkDate(w.date)} 更新</p></div>`;
 if(W.weeks.length>1)h+=`<div class="wkw" role="group" aria-label="週を選ぶ">${W.weeks.slice(0,12).map((x,i)=>`<button type="button" data-wk="${i}" aria-pressed="${i===W.i}">${wkDate(x.date)}</button>`).join("")}</div>`;
 if(w.intro)h+=`<p class="wki">${esc(w.intro)}</p>`;
 const ai=w.ai||{};
 h+=`<h3 class="sec">AI性能ランキング</h3>`;
 if(ai.note)h+=`<p class="wkn">${esc(ai.note)}</p>`;
 arr(ai.boards).forEach(b=>{h+=`<div class="wkb"><h4>${wkA(b.name,b.url)}${b.asOf?`<small>${esc(b.asOf)}時点</small>`:""}</h4><ol>${arr(b.rows).map(r=>`<li><span class="rk">${esc(r.rank)}</span><span class="md"><b>${esc(r.model)}</b><small>${esc(r.org)}</small></span>${r.score!=null&&r.score!==""?`<span class="sc">${esc(r.score)}</span>`:""}</li>`).join("")}</ol></div>`});
 if(!arr(ai.boards).length)h+=`<p class="wkn">今週のランキングはありません。</p>`;
 h+=`<h3 class="sec">最新ガジェット<small>${arr(w.gadgets).length}件</small></h3>`;
 h+=arr(w.gadgets).map(g=>`<div class="wkg wkgi"><div><b>${wkA(g.name,g.url)}</b><small>${[g.maker,g.price,g.jp].filter(Boolean).map(esc).join(" ・ ")}</small>${g.point?`<p>${esc(g.point)}</p>`:""}</div><span class="wkp">${url(g.img)?`<img src="${esc(url(g.img))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">`:""}</span></div>`).join("")||`<p class="wkn">今週はありません。</p>`;
 if(w.trend)h+=`<p class="wkn">傾向: ${esc(w.trend)}</p>`;
 h+=`<h3 class="sec">展示会<small>約2か月以内</small></h3>`;
 // 展示会は開催の早い順に1列で(2026-12-20 持ち主の希望)。ジャンルは各行の小さい札。会期の先頭の「月/日」を週の日付から見た年に読みかえて並べる
 const w0=new Date((w.date||"")+"T00:00:00"),exT=e=>{const m=/(\d{1,2})\/(\d{1,2})/.exec(e.dates||"");if(!m||isNaN(w0))return 9e15;let d=new Date(w0.getFullYear(),m[1]-1,+m[2]);if(d<w0-60*864e5)d=new Date(w0.getFullYear()+1,m[1]-1,+m[2]);return +d};
 const ex=arr(w.expos).map((e,k)=>({e,k,t:exT(e)})).sort((a,b)=>a.t-b.t||a.k-b.k).map(x=>x.e);
 h+=ex.length?ex.map(e=>`<div class="wke"><span class="wkeg">${e.tag?`<span class="tg">${esc(e.tag)}</span>`:""}${e.genre?`<small class="wkgn">${esc(e.genre)}</small>`:""}</span><b>${wkA(e.name,e.url)}</b><small>${[e.dates,e.venue].filter(Boolean).map(esc).join(" ・ ")}</small>${e.entry?`<small>${esc(e.entry)}</small>`:""}</div>`).join(""):`<p class="wkn">なし</p>`;
 if(arr(w.sources).length)h+=`<details class="wks"><summary>出典</summary><ul>${arr(w.sources).map(x=>`<li>${wkA(x.title||x.url,x.url)}</li>`).join("")}</ul></details>`;
 h+=`<p class="nwft">毎週月曜の朝に、主要なランキングサイト・ニュース・展示会の公式サイトを調べて更新しています。</p>`;
 return h;
}
body.addEventListener("click",e=>{const b=e.target.closest(".wkw button");if(!b)return;W.i=+b.dataset.wk||0;render();body.scrollTop=0});

addEventListener("popstate",()=>{if(!ownBack())close(true)});
addEventListener("keydown",e=>{if(e.key==="Escape"&&N.open&&!document.querySelector("dialog[open]"))close()});
body.addEventListener("click",e=>{const b=e.target.closest(".nwch button");if(!b)return;N.field=b.dataset.f;LS.set("mg-nw-f",N.field);body.querySelectorAll(".nwch button").forEach(x=>x.setAttribute("aria-pressed",x===b));$("nwback").innerHTML=backH()});
body.addEventListener("input",e=>{if(e.target.id!=="nwq")return;N.q=e.target.value.trim();$("nwback").innerHTML=backH()});
// 起動から少しあとに読み込んでおく(開いたときにすぐ出すため)。アプリに戻ったときも(1時間以上たっていれば)読み直す。
// 「ニュース」に付けていた新しい記事の赤い点は、持ち主の希望でなくした(2026-12-25)。前の版が端末に残した印も消す
let lastLoad=0;const soon=()=>{lastLoad=Date.now();load();wkLoad();try{["mg-nw-seen","mg-wk-seen"].forEach(k=>localStorage.removeItem(k))}catch(e){}};
setTimeout(soon,2500);
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&Date.now()-lastLoad>3600e3)soon()});
// 通信が戻ったら、取れなかったものだけ読み直す(画面に「接続が回復すると自動で読み込みます」と出しているので)
const retry=()=>{if(N.st==="err")load();if(W.st==="err")wkLoad();if(VI.st==="err")viLoad();if(H.st==="err")hlLoad(true)};
addEventListener("online",retry);
// 電波が弱いだけのとき(online が来ない)も、取れなかったものがあれば1分ごとに読み直す(画面が見えているときだけ)
setInterval(()=>{if(!document.hidden&&navigator.onLine!==false)retry()},60000);

/* ===== ニュース(ヤフーニュース・トピックスの主要・国内・国際・経済・エンタメ・スポーツ・IT・科学・地域の見出し) =====
   headlines.json は GitHub Actions「ニュースの見出し」が1時間ごとに news-data ブランチへ置く。raw.githubusercontent.com から読む。
   最後に読めた分は localStorage mg-hl に残し、電波がないときはそれを出す。見出しをタップするとヤフーニュースの記事を開く。 */
/* 2026-12-20 持ち主の判断(A案): 見出しを GitHub の公開ファイル(news-data の headlines.json)に置くのをやめた。
   見出しは持ち主の Google Apps Script(HL_LIVE)からだけ取り、2日分はそれぞれの端末(localStorage mg-hl)にためる */
/* 今の見出し(2026-12-20): GitHub の予定実行は何時間も遅れることがあるので、開いたとき・更新マークを押したとき・開いている間は5分ごとに
   ニュース専用の Google Apps Script(tools/headlines.gs。空のときは使わない)からも取り、headlines.json と合わせる(同じ記事は新しく取った方のコメント数・写真)。 */
const HL_LIVE="https://script.google.com/macros/s/AKfycbyhdWqRAW5aEo0uqLpl8xenRM1oVavDfvEkyUaLcOyhh07ZNJlz1vQm-nZYu9gwYiaBzw/exec";
/* 分類はヤフーニュース・トピックスと同じ並び(2026-12-20 持ち主の希望。「すべて」はやめて「主要」から) */
const HCATS=[["top-picks","主要"],["domestic","国内"],["world","国際"],["business","経済"],["entertainment","エンタメ"],["sports","スポーツ"],["it","IT"],["science","科学"],["local","地域"]], HCL=Object.fromEntries(HCATS), HKEYS=HCATS.map(x=>x[0]);
const H={data:null,cat:HKEYS.includes(LS.get("mg-hl-c"))?LS.get("mg-hl-c"):"top-picks",open:false,st:"idle",at:0};
try{const c=JSON.parse(LS.get("mg-hl")||"null");if(c&&c.cats)H.data=c}catch(e){}
document.head.insertAdjacentHTML("beforeend",`<style id="hl-css">
/* ヤフーニュースの見出し */
#hlrf{position:relative;flex:none;margin-left:-10px;width:36px;height:36px;display:grid;place-items:center;padding:0;border-radius:50%;background:rgba(255,255,255,.17);color:#fff;cursor:pointer;-webkit-tap-highlight-color:transparent}
#hlrf::after{content:"";position:absolute;inset:-5px -5px -5px 0}#hlrf:active{background:rgba(255,255,255,.32)}#hlrf.on svg{animation:hlrs .9s linear infinite}
@keyframes hlrs{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){#hlrf.on svg{animation:none}}
/* 速報の帯: 赤い札と、右から左へ流れる文 */
#hlbd>.hlq{display:flex;align-items:center;gap:8px;margin:8px calc(var(--px)*-1) 0;height:38px;background:var(--card);overflow:hidden}
.hlq>b{flex:none;align-self:stretch;display:flex;align-items:center;padding:0 12px 0 var(--px);background:#d92f2f;color:#fff;font-size:13px;font-weight:700}
.hlqw{flex:1;min-width:0;overflow:hidden;white-space:nowrap}
.hlqs{display:inline-block;padding-left:100%;font-size:15px;font-weight:700;color:var(--ink);animation:hlq 14s linear infinite;will-change:transform}
.ntd{font-size:11px;font-weight:600;color:var(--sub);margin-right:6px}.hlqs a{color:inherit;text-decoration:underline;text-underline-offset:3px}.hlqs i{font-style:normal;color:#d92f2f;margin:0 14px;font-size:10px;vertical-align:middle}
@keyframes hlq{from{transform:translate3d(0,0,0)}to{transform:translate3d(-100%,0,0)}}
@media(prefers-reduced-motion:reduce){.hlqw{overflow-x:auto}.hlqs{animation:none;padding-left:0}}
#ntlb{cursor:pointer;-webkit-tap-highlight-color:transparent}#ntlb::after{content:"";display:inline-block;width:5px;height:5px;margin-left:6px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:rotate(45deg) translateY(-2px)}
#ntlp{position:relative;z-index:4;margin:0 calc(var(--px)*-1);padding:12px var(--px) 14px;max-height:46vh;overflow:auto;background:var(--card);border-top:1px solid var(--line)}#ntlp .ntlt{margin:0;font-size:15px;line-height:1.6}#ntlp .ntlt+.ntlt{margin-top:10px;padding-top:10px;border-top:1px solid var(--line)}
/* 分類: 選んでいるものの下に波。上に止まっているときは下に細い線(.stk) */
.hlt{position:sticky;top:0;z-index:2;display:flex;gap:20px;margin:12px calc(var(--px)*-1) 0;padding:0 var(--px);background:var(--bg);overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}.hlt::-webkit-scrollbar{display:none}
.hlt.stk{box-shadow:0 1px 0 var(--line)}
.hlt button{position:relative;flex:0 0 auto;min-height:46px;padding:2px 0 8px;color:var(--sub);font-size:16px;font-weight:700;white-space:nowrap}
.hlt button::before{content:"";position:absolute;inset:0 -10px}/* 押せる所は見た目より横に広く */.hlt button{min-width:24px;text-align:center}.hlt button[aria-pressed=true]{color:var(--ink)}.hlt button[aria-pressed=true]::after{content:"";position:absolute;left:0;right:0;bottom:2px;height:7px;background:var(--acc);-webkit-mask:var(--wline) 0 0/21px 7px repeat-x;mask:var(--wline) 0 0/21px 7px repeat-x}
a.hll{display:block;color:inherit;text-decoration:none;padding:12px 0 16px;border-bottom:1px solid var(--line)}
a.hll h3{margin:11px 0 6px;font-size:23px;line-height:1.42;font-weight:700;text-wrap:balance}
.hlm{font-size:12.5px;color:var(--sub);display:flex;flex-wrap:wrap;gap:2px 10px;align-items:center}.hlm b{color:var(--pt);font-weight:600}.hlm .sk{padding:1px 6px;border-radius:4px;background:#c8371f;color:#fff;font-weight:700}
.hlc{white-space:nowrap}.hlc::before{content:"";display:inline-block;width:11px;height:9px;margin-right:4px;vertical-align:-1px;border:1.6px solid currentColor;border-radius:3px 3px 3px 0}
.hlr{display:grid;grid-template-columns:minmax(0,1fr) clamp(80px,22vw,100px);gap:12px;align-items:center;color:inherit;text-decoration:none;padding:13px 0;border-bottom:1px solid var(--line);min-height:92px}
a.hlr span.h{display:inline-block;margin-bottom:4px;font-size:16px;line-height:1.5;font-weight:600;text-wrap:balance}a.hlr br{display:none}
a.hlr .ph{width:auto;height:auto;aspect-ratio:3/2;border-radius:10px;overflow:hidden;background:var(--card2);position:relative}
a.hlr .ph img{width:100%;height:100%;object-fit:cover;display:block}
a.hll:active,a.hlr:active{opacity:.65}
@media(min-width:760px){.hlg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 36px}a.hll{display:grid;grid-template-columns:1.25fr 1fr;grid-template-rows:auto 1fr;gap:0 28px}a.hll .nwa{grid-row:span 2;max-height:none}a.hll h3{margin-top:0;font-size:28px}a.hll .hlm{align-self:start}}
</style>`);
document.body.insertAdjacentHTML("beforeend",`<div id="hl" role="region" aria-labelledby="hlt" hidden><div id="hlbd"></div></div>`);
const hb=$("hlbd"), hbtn=$("twl");
hb.addEventListener("scroll",()=>hlStk(),{passive:true});
const ago=d=>{const t=new Date(d);if(isNaN(t))return"";const m=Math.round((Date.now()-t)/60000);return m<1?"たった今":m<60?m+"分前":m<1440?Math.floor(m/60)+"時間前":`${t.getMonth()+1}/${t.getDate()}`};
const hm2=d=>{const t=new Date(d);return isNaN(t)?"":`${t.getMonth()+1}/${t.getDate()} ${String(t.getHours()).padStart(2,"0")}:${String(t.getMinutes()).padStart(2,"0")}`};
/* 出す見出し: まず、出てから12時間以内のものをコメントの多い順に(持ち主 2026-12-24「コメントが多いニュース順にして」。同じ数なら新しい順。
   6件(HL_MIN)より少ない分類だけ24時間以内に広げる。ヤフーの国際・科学などは朝にまとまって出るため)。
   HL_K 件に足りない分は、その下に、もっと前のものを新しい順に足す(持ち主 2026-12-26「最低20項目くらいは表示しておいて、古いものから消す」)。
   前のものをコメントの多い順にまぜると、何日も前の記事が上に居すわるので、下に分ける。
   主要は全部の分類から。分類名は主要以外で最初に出た分類。同じ記事が2つの分類にあるときは、多いほうのコメント数にそろえる(分類を切り替えても数が変わらないように) */
const HL_W=12,HL_MIN=6,HL_K=20,HL_SK=3;
function hlList(){
 const c=(H.data&&H.data.cats)||{},m=new Map(),now=Date.now(),cn=x=>Number.isInteger(x.n)?x.n:-1,nw=(p,q)=>+new Date(q.d)-+new Date(p.d);
 for(const k of HKEYS)for(const x of arr(c[k])){const t=+new Date(x&&x.d);if(!x||!x.u||!isFinite(t)||now-t>=HL_H*3600e3)continue;
  const o=m.get(x.u);
  if(!o)m.set(x.u,{...x,c:k==="top-picks"?"":k,ks:[k]});
  else{o.ks.push(k);if(cn(x)>cn(o))o.n=x.n;if(!o.c&&k!=="top-picks")o.c=k;if(!o.img&&x.img)o.img=x.img}}
 const top=H.cat==="top-picks",all=[...m.values()].filter(x=>top||x.ks.includes(H.cat)).map(x=>top?x:{...x,c:H.cat});
 const wi=h=>all.filter(x=>now-+new Date(x.d)<h*3600e3);let L=wi(HL_W);if(L.length<HL_MIN)L=wi(24);
 const on=new Set(L.map(x=>x.u));L.sort((p,q)=>cn(q)-cn(p)||nw(p,q));
 const R=L.length<HL_K?L.concat(all.filter(x=>!on.has(x.u)).sort(nw).slice(0,HL_K-L.length)):L;
 /* 主要の一番上は速報(持ち主「主要の1番見出しは速報がいいね」2026-12-26): ヤフーが主要に選んだ中で、いちばん新しい記事。3時間以内のエンタメ・スポーツ以外があれば、そちらを先に。3時間以内なら「速報」の札を付ける。2番目からはコメントの多い順のまま */
 if(!top)return R;
 const P=all.filter(x=>x.ks.includes("top-picks")).sort(nw),fr=x=>now-+new Date(x.d)<HL_SK*3600e3,hd=P.find(x=>fr(x)&&x.c!=="entertainment"&&x.c!=="sports")||P[0];
 return hd?[{...hd,sk:fr(hd)},...R.filter(x=>x.u!==hd.u)]:R}
const hurl=u=>typeof u==="string"&&/^https:\/\/news\.yahoo\.co\.jp\//.test(u)?u:null;
// HSW: スワイプ中(指で横に動かしている間と切り替えの動きの間)は描き直しを待たせ(pend)、終わったら1回だけ描く
const HSW={on:false,pend:false};
/* 持ち主からのお知らせ(2026-12-20 持ち主の希望): notice.json の items [{t:文, at:出した時刻, h:出しておく時間(はじめ24), u:https のリンク(任意)}] のうち、
   出してから h 時間以内のものを、主要のいちばん上に出す。ヤフーニュースの見出しとは別のものと分かるように「お知らせ」の札を付ける */
const NT={items:[],at:0,loading:null};const NTK={k:"",t0:0};
/* 速報(notice.json)はすぐ届くように: まず GitHub の API から main の中身を直接読む(公開ページの作り直しを待たない。数秒〜1分)。
   断られたら(回数制限など)10分は公開ページの notice.json だけを読む。ニュースを開いたとき・開いている間は30秒ごと・アプリに戻ったときに読む */
const NT_API="https://api.github.com/repos/tree4384/money-globe/contents/notice.json?ref=main";let NT_NOAPI=0;
function ntGet(){const pg=()=>fetch("notice.json?t="+Date.now(),{cache:"no-store"}).then(r=>{if(!r.ok)throw 0;return r.json()});
 if(Date.now()<NT_NOAPI)return pg();
 return fetch(NT_API+"&t="+Date.now(),{cache:"no-store",headers:{Accept:"application/vnd.github.raw"}}).then(r=>{if(!r.ok){if(r.status===403||r.status===429)NT_NOAPI=Date.now()+600000;throw 0}return r.json()}).catch(()=>pg())}
function ntLoad(force){if(NT.loading||(!force&&Date.now()-NT.at<10000))return;const was=JSON.stringify(NT.items);NT.loading=ntGet().then(j=>{NT.items=arr(j&&j.items).filter(x=>x&&typeof x.t==="string"&&x.t.trim()&&x.at);NT.at=Date.now()}).catch(()=>{}).finally(()=>{NT.loading=null;if(H.open&&JSON.stringify(NT.items)!==was)hlRender()})}
setInterval(()=>{if(H.open&&!document.hidden)ntLoad()},30000);document.addEventListener("visibilitychange",()=>{if(!document.hidden&&H.open)ntLoad(true)});setTimeout(()=>ntLoad(),2500);
/* 速報の履歴(持ち主の希望 2026-12-20): 赤い「速報」を押すと、今までの速報を新しい順に、帯の下の板で出す。外を押すと閉じる */
function ntLog(){const o=document.getElementById("ntlp");if(o){o.remove();return}const L=ntNow(),q=document.querySelector("#hlbd>.hlq");if(!q||!L.length)return;
 /* 履歴: 新しい順に3件まで、全文を入れた日と一緒に出す */
 const d=document.createElement("div");d.id="ntlp";d.setAttribute("role","dialog");d.setAttribute("aria-label","速報の履歴");
 d.innerHTML=L.map(x=>`<p class="ntlt"><small class="ntd">${(d=>(d.getMonth()+1)+"/"+d.getDate())(new Date(x.at))}</small>${esc(String(x.t).trim().slice(0,300))}</p>`).join("");
 q.insertAdjacentElement("afterend",d)}
document.addEventListener("pointerdown",e=>{const o=document.getElementById("ntlp");if(o&&!e.target.closest("#ntlp,#ntlb"))o.remove()},true);
function ntNow(){const now=Date.now();return NT.items.filter(x=>{const t=Date.parse(x.at),h=x.h===0?Infinity:Math.min(168,Math.max(1,+x.h||24));return isFinite(t)&&t<=now+300000&&now<t+h*3600e3}).sort((a,b)=>Date.parse(b.at)-Date.parse(a.at)).slice(0,3)}
function ntH(){const now=Date.now(),L=ntNow().slice(0,1);/* 帯に流すのは最新の1件だけ。3件までの履歴は赤い札を押すと出る(持ち主 2026-12-22「テロップには最新一件で、履歴には3件まで」) */
 if(!L.length)return"";
 const md=x=>(d=>(d.getMonth()+1)+"/"+d.getDate())(new Date(x.at));
 const tx=L.map((x,i)=>{const t=(i?`<small class="ntd">${md(x)}</small>`:"")+esc(x.t.trim().replace(/\s+/g," ").slice(0,300));return url(x.u)?`<a href="${esc(url(x.u))}" target="_blank" rel="noopener">${t}</a>`:t}).join('<i aria-hidden="true">◆</i>'),n=L.reduce((a,x)=>a+x.t.trim().length,0)+L.length*3;
 /* 画面を描き直しても(見出しの読み込み・分類の切り替え)、流れを最初からやり直さない: 流し始めた時刻を覚え、その続きの位置から始める */
 const du=Math.max(9,Math.round(6+n*.28));if(NTK.k!==tx){NTK.k=tx;NTK.t0=now}const dl=-(((now-NTK.t0)/1000)%du).toFixed(2);
 return `<div class="hlq" role="marquee" aria-label="速報"><b role="button" tabindex="0" id="ntlb" aria-label="速報の履歴を見る" aria-haspopup="dialog">${(d=>(d.getMonth()+1)+"/"+d.getDate())(new Date(L[0].at))} 速報</b><div class="hlqw"><span class="hlqs" style="animation-duration:${du}s;animation-delay:${dl}s">${tx}</span></div></div>`}
/* 写真を作り直さない(持ち主 2026-12-21「タブを切り替えると写真がまた読み込み直しになる」): 描き直すたびに img を新しく作ると、
   iPhone では読み込み済みの写真でも一度空の枠になる。読み込めた img を URL ごとに取っておき(IMP、200枚まで)、描き直したら同じ URL の所へその img をそのまま移す */
const IMP=new Map();
function imgKeep(root){const used=new Set();root.querySelectorAll("img[src]").forEach(im=>{const u=im.getAttribute("src");if(!u)return;const k=IMP.get(u);
 if(k&&k!==im&&!used.has(u)&&k.complete&&k.naturalWidth){used.add(u);k.className=im.className;k.alt=im.alt;im.replaceWith(k);IMP.delete(u);IMP.set(u,k);return}
 const reg=()=>{if(!im.naturalWidth||IMP.get(u))return;IMP.set(u,im);if(IMP.size>200)IMP.delete(IMP.keys().next().value)};if(im.complete)reg();else im.addEventListener("load",reg,{once:true})})}
function hlRender(force){
 if(HSW.on&&!force){HSW.pend=true;return}
 const L=hlList().filter(x=>hurl(x.u)&&x.t);
 let h=`<div class="nwhd"><div class="nwhr"><h2 class="t" id="hlt" tabindex="-1">ニュース</h2>${H.data&&H.data.updated?`<p class="up">${hm2(H.data.updated)} 更新</p>`:""}${HUBN}<button type="button" id="hlrf" class="${hlLoading?"on":""}" aria-label="${hlLoading?"更新中":"更新"}"${hlLoading?' aria-busy="true"':""}><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.34-5.66" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M20 4v5h-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div>${H.st==="err"&&L.length?'<p class="up">前回の取得分を表示しています</p>':""}</div>`;
 h+=ntH();
 h+=`<div class="hlt" role="group" aria-label="分類">${HCATS.map(([k,l])=>`<button type="button" data-c="${k}" aria-pressed="${H.cat===k}">${l}</button>`).join("")}</div><div id="hlpg">`;
 if(!L.length){h+=hlLoading?'<div class="nwmsg">読み込み中…</div>':H.st==="err"?'<div class="nwmsg"><b>現在、ニュースを取得できません</b>接続が回復すると自動で読み込みます。</div>':H.st==="load"||!H.data?'<div class="nwmsg">読み込み中…</div>':'<div class="nwmsg"><b>見出しはありません</b></div>';hb.innerHTML=h+"</div>";hlTab();return}
 const top=L[0], rest=L.slice(1);
 const meta=x=>`<span class="hlm">${x.sk?'<b class="sk">速報</b>':""}${x.c?`<b>${esc(HCL[x.c]||"")}</b>`:""}${esc(ago(x.d))}${Number.isInteger(x.n)&&x.n>=0?`<span class="hlc">コメント ${x.n.toLocaleString("ja-JP")}</span>`:""}</span>`;
 h+=`<a class="hll" href="${esc(hurl(top.u))}" target="_blank" rel="noopener"><div class="nwa">${url(top.img)?`<img src="${esc(url(top.img))}" alt="" referrerpolicy="no-referrer" onerror="this.remove()">`:art("digital")}</div><h3>${esc(top.t)}</h3>${meta(top)}</a>`;
 /* 主要に X の話題への入口(持ち主「主要に X の話題も」2026-12-20)。X の話題そのものは、X の決まりで自動では取れない(無料の公式の取り方が無く、勝手に読み取るのは不可)ので、
    X の投稿のトレンドが見られる Yahoo!リアルタイム検索を開く行を、いちばん上の記事のすぐ下に置く */
 if(H.cat==="top-picks")h+=XROW;
 h+=`<div class="hlg">${rest.map(x=>`<a class="hlr" href="${esc(hurl(x.u))}" target="_blank" rel="noopener"><span><span class="h">${esc(x.t)}</span><br>${meta(x)}</span><span class="ph">${url(x.img)?`<img src="${esc(url(x.img))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">`:""}</span></a>`).join("")}</div>`;
 h+=`<p class="nwft">出典: Yahoo!ニュース</p>`;/* 説明は書かない(持ち主「下の説明書きはいらない」2026-12-25)。出どころだけ残す */
 hb.innerHTML=h+"</div>";imgKeep(hb);hlTab();
}
// 選んでいる分類のボタンが見えるように、分類の列を横に動かす(描き直すと列が左に戻るため)
// 分類の列が上に止まり始めるスクロール位置(列の本来の位置。止まっているときの offsetTop は使えないので、すぐ上の行から求める)
function hlStkY(b=hb){const t=b.querySelector(".hlt"),u=t&&t.previousElementSibling;if(!u)return 0;return Math.max(0,u.offsetTop+u.offsetHeight+12-(parseFloat(getComputedStyle(b).paddingTop)||0))}
function hlStk(b=hb){const t=b.querySelector(".hlt");if(t)t.classList.toggle("stk",b.scrollTop>0&&b.scrollTop>=hlStkY(b)-.5)}
function hlTab(){hlStk();const p=hb.querySelector(".hlt [aria-pressed=true]");if(!p)return;const t=p.parentNode;t.scrollLeft=Math.max(0,p.offsetLeft-(t.clientWidth-p.offsetWidth)/2)}
// a に b を合わせる(記事ごとに、取った時刻 s が新しい方の中身。HL_H 時間より古いものは捨て、1分類 HL_N 件まで。12時間以内のものは何件でも残す)
const HL_H=168,HL_N=40; // 端末に残す時間(7日)と件数。届くのは1分類8件だけなので、20件(HL_K)に足りない分はここから出す
function hlMerge(a,b){
 const bs=b.updated||"",now=Date.now(),cats={};
 for(const k of HKEYS){
  const m=new Map();
  for(const x of arr(a&&a.cats&&a.cats[k]))if(x&&x.u)m.set(x.u,{...x,s:x.s||(a.updated||"")});
  for(const x of arr(b.cats&&b.cats[k]))if(x&&x.u){const o=m.get(x.u);if(!o||bs>=o.s)m.set(x.u,{...o,...x,img:x.img||(o&&o.img)||"",s:bs})}
  cats[k]=[...m.values()].filter(x=>{const t=new Date(x.d);return !isNaN(t)&&now-t<HL_H*3600e3}).sort((p,q)=>p.d<q.d?1:p.d>q.d?-1:0).filter((x,i)=>i<HL_N||now-new Date(x.d)<HL_W*3600e3);
 }
 const up=[a&&a.updated,b.updated].filter(Boolean).sort().pop()||"";
 return {updated:up,src:b.src||(a&&a.src)||"",cats};
}
let hlLoading=null;
function hlLoad(force){ntLoad(force);
 if(hlLoading)return hlLoading;
 if(!H.data)H.st="load";
 let got=0;
 const take=j=>{if(!j||!j.cats)throw 0;H.data=hlMerge(H.data,j);got++;H.st="ok";H.at=Date.now();LS.set("mg-hl",JSON.stringify(H.data));if(H.open)hlRender()};
 const ac=typeof AbortController==="function"?new AbortController():null,tm=setTimeout(()=>ac&&ac.abort(),30000);
 hlLoading=Promise.allSettled([
  !HL_LIVE?Promise.reject(0):fetch(HL_LIVE,{cache:"no-store",signal:ac?ac.signal:undefined}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{if(!j||j.ok!==true||!j.live)throw 0;take(j)})
 ]).then(()=>{clearTimeout(tm);if(!got)H.st="err"}).finally(()=>{hlLoading=null;if(H.open)hlRender()});
 if(H.open)hlRender();
 return hlLoading;
}
let hlY=0;
/* 見出しの一覧で見ていた位置。下のバーでほかの画面へ行って戻ったら、同じ分類なら同じ位置から(持ち主の希望 2026-12-25)。もう一度「ニュース」を押すと一番上へ */
let hlAt={c:"",y:0};const hlKeep=()=>{hlAt={c:H.cat,y:hb.scrollTop}};
// sw: 先端技術ウォッチの画面から切り替えたとき {y}(履歴は増やさない)
function hlOpen(sw){
 sw=sw&&typeof sw.y==="number"?sw:null;
 H.open=true;hubSet("hl");hlY=sw?sw.y:scrollY;$("hl").hidden=false;$("hl").style.display="flex";nwMode(true);hlRender();hb.scrollTop=hlAt.c===H.cat?hlAt.y:0;
 if(Date.now()-H.at>300000)hlLoad();
 hst("hl",sw);
 $("hlt")?.focus?.({preventScroll:true});
}
function hlClose(fromPop,tab){if(!H.open)return;hlKeep();H.open=false;$("hl").hidden=true;$("hl").style.display="none";nwMode(false);scrollTo(0,hlY);if(!tab)hbtn.focus({preventScroll:true});if(!fromPop&&history.state&&history.state.hl)goBack()}

/* 下の切り替えバーのほかの行き先を押したら、ニュースを閉じてからそのページへ(ページの切り替えは index.html の #pgt の処理) */
/* 国の共有リンク(#c=)が、開いているニュースの上に来たとき用 */window.MG_HOME=()=>{if(H.open)hlClose(false,true);else if(N.open)close(false,true)};
$("pgt").addEventListener("click",e=>{const b=e.target.closest("button");if(!b||!H.open&&!N.open)return;
 /* うしろの画面を一瞬見せないように、この切り替えだけは入れ物(#pvid)の出し入れの動きを止める */
 const v=$("pvid");v.style.transition="none";requestAnimationFrame(()=>requestAnimationFrame(()=>{v.style.transition=""}));
 if(H.open)hlClose(false,true);else close(false,true);
 /* ニュースを開く前と同じ行き先なら、閉じるだけ(世界の一覧を見ていたとき、相場へめくられないように) */
 if(b.dataset.pg===document.documentElement.dataset.pg)e.stopImmediatePropagation()},true);
addEventListener("popstate",()=>{if(!ownBack())hlClose(true)});
addEventListener("keydown",e=>{if(e.key==="Escape"&&H.open&&!document.querySelector("dialog[open]"))hlClose()});

// ニュースの画面を開いている間は5分ごとに最新を取る(アプリに戻ってきたときも、5分たっていれば取る)
setInterval(()=>{if(H.open&&!document.hidden&&Date.now()-H.at>=300000)hlLoad()},30000);
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&H.open&&Date.now()-H.at>=300000)hlLoad()});
hb.addEventListener("click",e=>{if(e.target.closest("#hlrf")){if(!hlLoading)hlLoad(true);return}if(e.target.closest("#ntlb")){ntLog();return}const b=e.target.closest(".hlt button");if(!b||HSW.on)return;H.cat=b.dataset.c;LS.set("mg-hl-c",H.cat);hlRender()});
// 記事の一覧を左右にスワイプして、となりの分類へ(2026-12-20 持ち主の希望。ヤフーニュースのアプリと同じ。端はつながっている: 地域の次は主要)。
// 一覧(#hlpg)だけを指にそのまま付いて動かし、離したら画面の外へ送り出して、次の分類を反対側から入れる(写真や見出しを1つずつ動かさない)。
// 横に動かし始めたら縦のスクロールは止める。分類ボタンの列の上では動かさない(列を横に流すため)。
/* o: b=動く所の入れ物・pg=指に付いて動かす部品の id・S=スワイプ中の印・keys/cur/set=タブの並びと今のタブ・draw=描き直し・stk=タブが上に付く位置・skip=払っても動かさない所・off=使わないとき */
function swBind(o){const hb=o.b;let sx=null,sy=0,lock=0,dx=0,busy=false,vx=0,lx=0,lt=0,tm=[],fin=null;const rm=matchMedia("(prefers-reduced-motion: reduce)");
 const set=(x,ms)=>{const el=$(o.pg);if(!el)return;el.style.transition=ms?`transform ${ms}ms cubic-bezier(.25,.8,.3,1)`:"none";el.style.transform=x?`translate3d(${x}px,0,0)`:"";el.style.willChange=x||ms?"transform":""};
 const later=(f,ms)=>tm.push(setTimeout(f,ms));
 // 動きが終わったら: 後片付けをして、待たせていた描き直しを1回だけ(位置はそのまま)
 const done=()=>{tm.forEach(clearTimeout);tm=[];fin=null;busy=false;o.S.on=false;set(0);if(o.S.pend){o.S.pend=false;const y=hb.scrollTop;o.draw();hb.scrollTop=y}};
 const back=()=>{set(0,200);later(done,210)};
 hb.addEventListener("touchstart",e=>{
  if(e.touches.length!==1){if(sx!=null&&lock===1)back();sx=null;return} // 2本目の指が来たら元へ戻す
  if(e.target.closest(o.skip)||(o.off&&o.off())){sx=null;return}
  if(busy&&fin)fin(); // 切り替えの動きの途中で次を払ったら、今の動きをすぐ終わらせて受ける
  sx=e.touches[0].clientX;sy=e.touches[0].clientY;lock=0;dx=0;lt=performance.now();lx=sx;vx=0},{passive:true});
 hb.addEventListener("touchmove",e=>{if(sx==null)return;dx=e.touches[0].clientX-sx;const dy=e.touches[0].clientY-sy,now=performance.now(),x=e.touches[0].clientX;if(now-lt>0){vx=vx*.4+(x-lx)/(now-lt)*.6;lx=x;lt=now}
  if(!lock&&(Math.abs(dx)>6||Math.abs(dy)>6)){lock=Math.abs(dx)>Math.abs(dy)*.8?1:2;if(lock===1){o.S.on=true;tm.forEach(clearTimeout);tm=[]}}
  if(lock!==1)return;if(e.cancelable)e.preventDefault();if(!rm.matches)set(dx)},{passive:false});
 const end=()=>{if(sx==null)return;sx=null;if(lock!==1)return;
  const W=hb.clientWidth||360,ad=Math.abs(dx),fl=performance.now()-lt<120&&Math.abs(vx)>.4&&Math.sign(vx)===Math.sign(dx);
  if(ad<W*.22&&!(ad>30&&fl)){back();return} // 少しだけ・ゆっくりなら元へ戻す(速く払えば短くても次へ)
  const n=o.keys.length,i=o.keys.indexOf(o.cur()),j=(i+(dx<0?1:-1)+n)%n,dir=dx<0?-1:1;
  let shown=false;
  const show=()=>{if(shown)return;shown=true;const y=hb.scrollTop;o.set(o.keys[j]);o.S.pend=false;o.draw();
   // 下まで読んでいたら、分類ボタンの列が上に来る位置へ(いちばん上まで飛ばない)
   hb.scrollTop=Math.min(y,o.stk())};
  if(rm.matches){show();done();return}
  busy=true;fin=()=>{show();done()};set(dir*W,170);
  later(()=>{show();set(-dir*W*.5);requestAnimationFrame(()=>requestAnimationFrame(()=>{if(!busy)return;set(0,230);later(done,240)}))},170)};
 hb.addEventListener("touchend",end);hb.addEventListener("touchcancel",()=>{if(sx==null)return;sx=null;if(lock===1)back()});}
swBind({b:hb,pg:"hlpg",S:HSW,keys:HKEYS,cur:()=>H.cat,set:k=>{H.cat=k;LS.set("mg-hl-c",k)},draw:()=>hlRender(true),stk:hlStkY,skip:".hlt"});
swBind({b:body,pg:"nwpg",S:NSW,keys:NTABS.map(x=>x[0]),cur:()=>HCUR,set:nwSet,draw:()=>render(true),stk:nwStkY,skip:".hlt,.nwch,.wkw,.nwp,input",off:()=>!lkOK()});
/* ホーム画面のアプリ(standalone)では、外のリンクを「新しい窓」でなく同じ窓で開く(持ち主の希望 2026-12-20)。
   iPhone はアプリの上に重なる画面(左上の「完了」で戻る)で開くので、Safari やヤフーのアプリへ移らない。
   戻ったときにアプリが最初から読み直されても、開いていた画面(ニュース・先端技術ウォッチ・週のまとめ)と位置に戻す(sessionStorage mg-ret、30分まで)。 */
const SA=()=>navigator.standalone===true||matchMedia("(display-mode: standalone)").matches;
const SS={get:k=>{try{return sessionStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{sessionStorage.setItem(k,v)}catch(e){}},del:k=>{try{sessionStorage.removeItem(k)}catch(e){}}};
// 今の画面と位置を残す(読み直されたら、いちばん下の処理が同じ所に戻す)
const retSave=()=>{SS.set("mg-ret",JSON.stringify(H.open?{s:"hl",y:hb.scrollTop}:N.open?{s:"nw",wk:W.on,vi:VIM,y:body.scrollTop}:{s:"home",y:scrollY,g:window.MG_RET&&MG_RET.get()}));SS.set("mg-ret-t",String(Date.now()))};
document.addEventListener("click",e=>{
 const a=e.target.closest&&e.target.closest('a[target="_blank"]');
 // data-app のリンク(X)は横取りしない: iPhone がそのアプリを開けるのは、リンクを指で押したときだけ(スクリプトで移ると開かない)
 if(!a||!SA()||a.hasAttribute("data-app")||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey)return;
 let u;try{u=new URL(a.href,location.href)}catch(x){return}
 if(u.protocol!=="https:"||u.origin===location.origin)return;
 e.preventDefault();
 retSave();
 // タップしたらすぐ反応を見せる(行を光らせ「開いています…」)。表示が出てから移る(2026-12-20 持ち主「スムーズじゃない」)
 a.classList.add("opening");opMsg(true);
 requestAnimationFrame(()=>requestAnimationFrame(()=>{location.href=u.href}));
},true);
// 記事を開いている合図。戻ってきたら消す
function opMsg(on){let m=document.getElementById("opmsg");
 if(!on){if(m)m.remove();for(const x of document.querySelectorAll("a.opening"))x.classList.remove("opening");return}
 if(!m){m=document.createElement("div");m.id="opmsg";m.setAttribute("role","status");m.innerHTML="<i></i>開いています…";document.body.appendChild(m)}}
document.head.insertAdjacentHTML("beforeend",`<style id="op-css">
a.opening{opacity:.55;transition:opacity .1s}
#opmsg{position:fixed;left:50%;bottom:calc(84px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:60;display:flex;align-items:center;gap:8px;padding:11px 18px;border-radius:999px;background:var(--ink);color:var(--card);font-size:14px;font-weight:700;pointer-events:none}
#opmsg i{width:14px;height:14px;border:2px solid var(--acc);border-top-color:transparent;border-radius:50%;animation:ptrs .8s linear infinite}
@media(prefers-reduced-motion:reduce){#opmsg i{animation:none}}
</style>`);
document.addEventListener("touchstart",()=>{},{passive:true}); // iPhone で押したときの :active の色を出すため
/* 記事を開いたあと読み直されずに戻ると、途中で止まった写真が「？」のまま残る(iPhone)。開いている画面を描き直して写真を読み直す(位置はそのまま)。
   それでも出ない写真(読み込み済みで大きさ0)は消して、写真の枠だけにする */
const fixImgs=()=>{for(const im of document.querySelectorAll("#hl img,#nw img"))if(im.complete&&!im.naturalWidth){const n=im.nextElementSibling;if(n&&n.tagName==="I")n.remove();im.remove()}};
const reshow=()=>{if(H.open){const y=hb.scrollTop;hlRender();hb.scrollTop=y}if(N.open){const y=body.scrollTop;render();body.scrollTop=y}setTimeout(fixImgs,8000)};
addEventListener("pageshow",e=>{opMsg(false);if(e.persisted)reshow()});
document.addEventListener("visibilitychange",()=>{if(document.hidden)return;opMsg(false);if(SS.get("mg-ret"))reshow();else setTimeout(fixImgs,3000);setTimeout(()=>{if(!UPR){SS.del("mg-ret");SS.del("mg-ret-t")}},1500)});
/* 新しい版への入れかえ: iPhone のホーム画面アプリは、閉じずに戻ると前の版のまま動き続ける(持ち主の画面が何度も前の版だった。2026-12-24)。
   戻ってきたとき(10秒以上離れたあと)と開いて4秒後に、公開中の sw.js の番号を見て、今の画面(index.html の MG_V)より新しければ同じ所を開いたまま読み直す。
   指が触れたあと・動画や要望の画面を開いているとき・要望を送っている途中(YB_BUSY)・同じ番号で一度試したあとは読み直さない(次に戻ってきたときに入れかわる) */
let UPR=false,UPV=0,TCH=0,HID=0,VIS=Date.now();
const upGo=()=>{const v=window.MG_V||0;if(UPR||window.YB_BUSY||!v||UPV<=v||TCH>=VIS||document.hidden||SS.get("mg-up")===String(UPV))return;
 if(document.querySelector("dialog[open]")||document.fullscreenElement||document.getElementById("vp")||/^(INPUT|TEXTAREA)$/.test((document.activeElement||{}).tagName||""))return;
 SS.set("mg-up",String(UPV));UPR=true;retSave();location.reload()};
const upChk=()=>{fetch("sw.js?u="+Date.now(),{cache:"no-store"}).then(r=>r.ok?r.text():"").then(t=>{const m=/const CACHE = "money-globe-(\d+)"/.exec(t);if(m){UPV=+m[1];upGo()}}).catch(()=>{})};
for(const t of ["touchstart","mousedown","keydown","wheel"])addEventListener(t,()=>{TCH=Date.now()},{capture:true,passive:true});
/* 新しい版を端末にしまうしくみ(sw.js)が動いていない端末は、つながると確かめたあと(upChk の中)だけ */
document.addEventListener("visibilitychange",()=>{const n=Date.now();if(document.hidden){HID=n;return}VIS=n;if(!HID||n-HID<10000)return;if(navigator.serviceWorker&&navigator.serviceWorker.controller)upGo();upChk()});
setTimeout(upChk,4000);
{const r=SS.get("mg-ret"),t=+SS.get("mg-ret-t")||0;SS.del("mg-ret");SS.del("mg-ret-t");
 let o=null;try{o=JSON.parse(r||"null")}catch(e){}
 /* 開いたときの最初の画面はニュース(持ち主 2026-12-26)。決めるのは index.html の先頭(MG_NW0) */
 if(!(o&&o.s&&Date.now()-t<1800e3)){if(window.MG_NW0){const s=history.state;if(s&&(s.hl||s.nw))try{history.replaceState(null,"")}catch(e){}hlOpen({y:0})}}else{const y=+o.y||0;
  /* {y:0}: 読み直しで開き直すだけなので、履歴は増やさない */
  if(o.s==="hl"){hlOpen({y:0});const go=()=>{hb.scrollTop=y};go();hlLoad().then(go)}
  else if(o.s==="nw"){open(!!o.wk,{y:0},!!o.vi);const go=()=>{body.scrollTop=y};go();(o.wk?wkLoad():load()).then(()=>requestAnimationFrame(go))}
  else if(o.s==="home")addEventListener("load",()=>{scrollTo(0,y);if(o.g&&window.MG_RET)MG_RET.set(o.g)},{once:true})}}
})();
