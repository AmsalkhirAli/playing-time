# Playing Time — project handoff

Recap of a Claude chat (27 Nov 2026) in which a youth-soccer playing-time tracker was designed, built and prepared for hosting. Use this file as context for Claude Code; all source files are included at the end.

## 1. Goal

A phone app for a youth soccer coach/team delegate to:

- keep a squad list;
- put players on the pitch and take them off during a match;
- see each player's playing time in real time;
- know who was on the bench, and when;
- share playing time fairly for a given format, e.g. **4 periods × 20 min**.

## 2. What was built

A single self-contained `index.html` (HTML + CSS + vanilla JS, no framework, no build step), later turned into an installable offline **PWA**.

**Squad tab**
- Add players (shirt number + name) one by one, or paste a list (one per line, e.g. `7 Rayan`).
- "Here" checkbox: untick absent or injured players; they leave the fair-share maths. Unticking a player who is on the pitch takes them off.
- 📌 "plays the full game" (e.g. a keeper): excluded from the rotation maths.
- Match format steppers: number of periods (default 4), minutes per period (default 20), players on the pitch (default 8; U10/U12 often play 8v8).
- Shows the fair share per player for the current squad.
- "Start a new match (keeps the squad)".

**Match tab**
- Scoreboard header: period (P1/4), big amber clock, time left, state (Ready / Live / Paused / Time up / Break / Full time).
- Buttons: Kick-off / Pause / Resume / Start P2…, End P1… / End match, Undo.
- Player cards on the pitch (sorted by most played) and on the bench (sorted by most time still needed). Each card shows minutes played, the fair-share target, a progress bar, "on m:ss" (current stint) or "off m:ss" (time since last on), and "x:xx to go" or "✓ fair share".
- Substitution: tap a pitch player, then a bench player (or the other way round) to swap. If the pitch isn't full, tapping a bench player sends them straight on. A bottom bar offers "Move to bench" and "Cancel".
- "Fairest change now" suggestion card with a one-tap "Make change" button.
- "Pick fairest lineup for P{n}" / "Pick a starting lineup for me" while the clock is stopped.
- The clock auto-stops at the period length, beeps and vibrates (vibration doesn't work on iOS). "Play extra time" lets it run past.
- Undo stack (lineup changes only; cleared at the end of each period).
- Latest 6 events.

**Stats tab**
- Table per player: played, bench time, fair share, minutes per period. Red = more than 2 min behind where they should be by now.
- Timeline per player (green = on the pitch, pale = bench) with period dividers and a "now" marker. This answers "who was on the bench when".
- Full match log (start of each period with the bench list, every substitution, time up, end of period).
- "Share summary": uses the native share sheet (WhatsApp etc.), falls back to the clipboard.

## 3. How it works (key logic)

**Time model.** Time is measured in *game milliseconds* that only advance while the clock runs.
- `periodElapsed = accum + (runStart ? Date.now() − runStart : 0)`
- `gameNow = base + periodElapsed`, where `base` is the game time at the start of the current period.
- Using wall-clock timestamps (`Date.now()`) means the clock stays correct when the screen locks or the page reloads.

**Stints.** Every spell on the pitch is a stint `{pid, period, s, e}` (start and end in game ms, `e = null` while still on).
- Played time = Σ (`e ?? gameNow`) − `s`.
- Per-period minutes filter stints by `period`.
- At the end of a period all open stints are closed; at the next period new stints open for the players still on the pitch.
- Changes made while the clock is stopped produce zero-length stints, which are removed.

**Fair share.**
- `pool` = available players who are not 📌; `slots` = players on pitch − available 📌 players.
- `ratio = min(1, slots / pool)`, `target = totalMatchTime × ratio`.
- Example: 12 players, 8 on the pitch, 4 × 20 = 80 min → target = 80 × 8/12 = 53.33 min = **53:20** each (67%).
- 📌 players have target = total match time.

**Suggestion.**
- Expected time so far = `gameNow × ratio`; `behind(p) = expected − played(p)`.
- Pick the bench player with the largest `behind` and the pitch player with the smallest (most ahead), excluding 📌 players.
- Suggest the swap when the gap is more than 60 s.
- Example: after 30 min with ratio 8/12, expected = 20:00. Bench player at 10:00 is 10:00 behind; pitch player at 26:00 is 6:00 ahead. Gap = 16:00 → suggest the swap.

**Auto lineup.** 📌 players first, then the pool sorted by least played (tie-break: currently on the bench, then shirt number). The first N are picked.

**Persistence.** The whole state is stored as JSON in `localStorage` under the key `playing-time-v1`.
```
{ settings:{periods, periodMin, onField},
  players:[{id,num,name,avail,pin}],
  match:{period, accum, runStart, base, allowOver, periodOver, started, finished,
         onPitch:[ids], stints:[...], log:[{p, pt, txt}], periodStarts:[gameMs]} }
```

**Rendering.** `render()` rebuilds the active tab only on state changes. A 500 ms interval updates `[data-t]` elements (played, bar, need, stint) in place, so tap targets aren't replaced mid-tap. It also checks for auto-stop. The Stats tab re-renders every 2 s while the clock runs.

**Other details.**
- The Screen Wake Lock API keeps the screen on while the clock runs, and is re-requested when the page becomes visible again.
- The PWA version adds a Web Audio beep (three tones) at time up. The audio is unlocked on the first tap or Start, and `navigator.audioSession.type = 'playback'` is set so it can play with the iOS silent switch on (iOS 17+; test it).
- Light and dark theme via CSS variables, with safe-area insets for the iPhone notch.
- Fonts: Barlow Condensed (numbers, headings) and Barlow (body) from Google Fonts. The service worker caches them for offline use.

## 4. Hosting decisions and facts discussed

- **Claude artifact link.** First version published at a private claude.ai artifact link (shareable). Anthropic's help pages give no expiry; the link stays until the artifact is deleted. Data lives in the browser's localStorage on each device, so another browser, phone or the Claude app shows an empty squad. A backup copy of the HTML was recommended.
- **Where it runs.** Static HTML; all logic runs in the browser. Internet is needed to load it (for the hosted version), not during the match.
- **Options compared.**
  - PWA (about 1 hour, chosen).
  - Capacitor wrapper for the App Store (a few days, needs a Mac with Xcode and an Apple Developer account at $99/year; Apple may reject thin web wrappers, so add native value such as a Live Activity with the match clock on the lock screen, haptics, sounds).
  - SwiftUI rewrite (2–4 weeks part-time).
  - SaaS.
- **SaaS considerations.** Accounts, clubs, teams and several coaches per team with live sync; possible stack Spring Boot + PostgreSQL + Keycloak + React. Offline-first sync is the hardest part. GDPR: children's data, EU hosting, privacy policy, data processing agreements with clubs. Plus billing, support and uptime. The suggested path: PWA → use it for a season → backend if other coaches want it → App Store only if clearly needed.
- **PWA on iPhone.**
  - Needs HTTPS. Install via Safari → Share → Add to Home Screen.
  - The Vibration API isn't supported, hence the beep.
  - No alert when the phone is locked (JS is paused), but the time stays correct thanks to timestamps.
  - Wake lock works on recent iOS; setting auto-lock to "Never" on match day is a backup.
  - The home-screen app has its own storage, separate from Safari.
- **GitHub Pages.** Free for public repos (GitHub Free); private repos need a paid plan. Limits: 1 GB site, ~100 GB/month soft bandwidth. Not allowed as free hosting for a commercial SaaS. HTTPS is included and custom domains are possible. The public repo contains no player data.

## 5. Deploy (macOS, GitHub CLI)

```bash
brew install gh          # once
gh auth login            # once
cd ~/playing-time        # folder containing the files below
git init -b main && git add . && git commit -m "Playing Time PWA"
gh repo create playing-time --public --source=. --push
gh api -X POST "repos/{owner}/{repo}/pages" -f "source[branch]=main" -f "source[path]=/"
gh api "repos/{owner}/{repo}/pages" --jq .html_url   # live after 1–2 min
```

Then on the iPhone: open the URL in Safari → Share → Add to Home Screen → enter the squad in the installed app.

**Updating:** edit `index.html`, bump `CACHE` in `sw.js` (`playing-time-v1` → `playing-time-v2`), then commit and push.

## 6. Possible next steps

- Sync between devices (assistant coach view): needs a backend or shared storage.
- Rotation planner before the match (planned subs per period).
- Per-season stats across matches; export to CSV.
- Native wrapper with a Live Activity for the lock-screen clock.
- Multi-team SaaS (see section 4).

## 7. Files

| File | Purpose |
|---|---|
| `index.html` | The whole app (UI, logic, styles) plus PWA meta tags and service worker registration |
| `manifest.json` | PWA manifest (name, colors, icons, standalone display) |
| `sw.js` | Service worker: offline cache, stale-while-revalidate for app files, font caching |
| `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` | App icons (binary; regenerate with `generate_icons.py`) |
| `generate_icons.py` | Pillow script that draws the icons (turf green, centre circle, amber clock) |
| `README.md` | Short repo readme |

## 8. Source code

### `index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Playing Time</title>
<meta name="theme-color" content="#0f4d32">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Playing Time">
<link rel="manifest" href="manifest.json">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" href="icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#eef2ee; --surface:#ffffff; --surface2:#e3e9e3; --ink:#152019; --muted:#5e6b62; --line:#d3dbd4;
  --turf:#0f4d32; --turf2:#0b3b26; --chalk:#f4f7f3; --amber:#f2b632;
  --on:#25865a; --on-soft:#dcefe4; --bench:#a8741c; --bench-soft:#f6ead2;
  --sel:#2563eb; --danger:#b23a2b; --ok:#25865a;
  color-scheme:light;
  box-sizing:border-box;
  padding-top:env(safe-area-inset-top,0px);
  padding-bottom:env(safe-area-inset-bottom,0px);
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#0e1511; --surface:#17211b; --surface2:#1f2b24; --ink:#e7eee9; --muted:#97a69c; --line:#2b3a31;
    --turf:#0a3322; --turf2:#072618; --chalk:#eef3ef; --amber:#f5c04a;
    --on:#46b37f; --on-soft:#173426; --bench:#e0a43c; --bench-soft:#33281a;
    --sel:#6b9bff; --danger:#ef7564; --ok:#46b37f;
    color-scheme:dark;
  }
}
:root[data-theme="dark"]{
  --bg:#0e1511; --surface:#17211b; --surface2:#1f2b24; --ink:#e7eee9; --muted:#97a69c; --line:#2b3a31;
  --turf:#0a3322; --turf2:#072618; --chalk:#eef3ef; --amber:#f5c04a;
  --on:#46b37f; --on-soft:#173426; --bench:#e0a43c; --bench-soft:#33281a;
  --sel:#6b9bff; --danger:#ef7564; --ok:#46b37f;
  color-scheme:dark;
}
*,*::before,*::after{box-sizing:inherit}
html{scroll-padding-top:env(safe-area-inset-top,0px)}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.4 "Barlow",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-tap-highlight-color:transparent}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:10;background:var(--turf)}
button{font:inherit;color:inherit;cursor:pointer}
button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid var(--sel);outline-offset:2px}
.cond{font-family:"Barlow Condensed","Arial Narrow",system-ui,sans-serif}

/* Scoreboard header */
header{position:sticky;top:env(safe-area-inset-top,0px);z-index:20;background:var(--turf);color:var(--chalk);
  background-image:repeating-linear-gradient(90deg,transparent 0 48px,rgba(255,255,255,.035) 48px 96px)}
.hd{max-width:960px;margin:0 auto;display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:12px;padding:10px 16px 4px}
.per{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-size:30px;font-weight:700;line-height:1}
.per small{font-size:17px;font-weight:500;opacity:.7;margin-left:3px}
.clockwrap{text-align:center}
.clock{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-weight:700;font-size:58px;line-height:.95;color:var(--amber);
  font-variant-numeric:tabular-nums;letter-spacing:.5px;text-shadow:0 0 18px rgba(242,182,50,.25)}
.rem{font-size:14px;opacity:.8;font-variant-numeric:tabular-nums}
.state{font-size:14px;font-weight:600;padding:4px 10px;border-radius:999px;background:rgba(255,255,255,.12);white-space:nowrap}
.state.live{background:var(--amber);color:#1d1606}
.ctrl{max-width:960px;margin:0 auto;display:flex;gap:8px;padding:8px 16px}
.ctrl .btn{flex:1}
.ctrl #bUndo{flex:0 0 auto}
.tabs{max-width:960px;margin:0 auto;display:flex;padding:0 8px}
.tabs button{flex:1;background:none;border:0;color:var(--chalk);opacity:.7;padding:10px 4px 12px;font-weight:600;font-size:16px;border-bottom:3px solid transparent}
.tabs button.act{opacity:1;border-bottom-color:var(--amber)}

.btn{border:1px solid var(--line);background:var(--surface);color:var(--ink);border-radius:10px;padding:11px 14px;font-weight:600;min-height:46px}
header .btn{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.22);color:var(--chalk)}
header .btn.primary{background:var(--amber);border-color:var(--amber);color:#1d1606}
.btn.primary{background:var(--turf);border-color:var(--turf);color:#fff}
.btn.danger{color:var(--danger)}
.btn:disabled{opacity:.4;cursor:default}

main{max-width:960px;margin:0 auto;padding:14px 14px 120px}
.tab[hidden]{display:none}
h2{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-size:22px;font-weight:600;margin:0 0 10px}
h3{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-size:20px;font-weight:600;margin:20px 2px 8px;display:flex;justify-content:space-between;align-items:baseline}
h3 span{font-family:"Barlow",sans-serif;font-size:14px;font-weight:500;color:var(--muted)}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:14px}
.hint{color:var(--muted);font-size:14px;margin:8px 0 0}
.empty{text-align:center;color:var(--muted);padding:40px 16px}

.note{border-radius:12px;padding:12px 14px;margin-bottom:10px;font-size:15px;background:var(--surface2)}
.note.warn{background:var(--bench-soft)}
.note b{font-weight:600}
.sugg{background:var(--surface);border:2px solid var(--sel);border-radius:14px;padding:12px 14px;margin-bottom:6px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.sugg .txt{flex:1;min-width:200px}
.sugg .txt small{display:block;color:var(--muted)}
.in{color:var(--on);font-weight:600}.out{color:var(--bench);font-weight:600}

/* Player cards */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:8px}
.pc{display:flex;flex-direction:column;gap:4px;text-align:left;background:var(--surface);border:1px solid var(--line);border-left:5px solid var(--on);
  border-radius:12px;padding:9px 10px 9px 10px;min-height:96px;transition:transform .08s}
.pc:active{transform:scale(.98)}
.pc.bn{border-left-color:var(--bench)}
.pc.sel{outline:3px solid var(--sel);outline-offset:-1px}
.pc-top{display:flex;align-items:center;gap:6px;min-width:0}
.num{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-weight:700;font-size:15px;min-width:24px;height:24px;border-radius:6px;display:inline-grid;place-items:center;background:var(--surface2);padding:0 4px}
.nm{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}
.pc-mid{display:flex;align-items:baseline;gap:5px}
.big{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-weight:700;font-size:26px;line-height:1;font-variant-numeric:tabular-nums}
.tgt{font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums}
.bar{height:6px;border-radius:3px;background:var(--surface2);overflow:hidden}
.bar i{display:block;height:100%;background:var(--on);width:0}
.pc.bn .bar i{background:var(--bench)}
.pc-bot{display:flex;justify-content:space-between;gap:6px;font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums}
.pc-bot .ok{color:var(--ok);font-weight:600}
.absent{font-size:14px;color:var(--muted);margin-top:12px}

.log{list-style:none;margin:0;padding:0;font-size:14px}
.log li{display:flex;gap:10px;padding:7px 0;border-bottom:1px solid var(--line)}
.log li:last-child{border-bottom:0}
.log time{font-variant-numeric:tabular-nums;color:var(--muted);white-space:nowrap;min-width:64px}

/* Selection bar */
.selbar{position:fixed;left:0;right:0;bottom:0;z-index:30;background:var(--surface);border-top:1px solid var(--line);
  padding:12px 16px calc(12px + env(safe-area-inset-bottom,0px));box-shadow:0 -6px 20px rgba(0,0,0,.12)}
.selbar[hidden]{display:none}
.selbar .in2{max-width:960px;margin:0 auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.selbar p{margin:0;flex:1;min-width:180px;font-size:15px}

/* Squad */
.fmt{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}
.step{background:var(--surface2);border-radius:12px;padding:10px 12px}
.step span{display:block;font-size:14px;color:var(--muted);margin-bottom:4px}
.step div{display:flex;align-items:center;justify-content:space-between}
.step b{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-size:28px;font-weight:700}
.step button{width:42px;height:42px;border-radius:10px;border:1px solid var(--line);background:var(--surface);font-size:22px;line-height:1}
.addrow{display:flex;gap:8px}
input[type=text],textarea{font:inherit;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 12px;min-height:46px;width:100%}
#inNum{width:64px;flex:0 0 64px}
details{margin-top:12px}
summary{cursor:pointer;color:var(--muted);font-size:15px}
details textarea{margin:8px 0}
.roster{list-style:none;margin:0;padding:0}
.roster li{display:flex;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--line)}
.roster li:last-child{border-bottom:0}
.roster li.off .nm{opacity:.45;text-decoration:line-through}
.chip{display:inline-flex;align-items:center;gap:5px;font-size:14px;padding:6px 9px;border-radius:999px;background:var(--surface2);white-space:nowrap;cursor:pointer}
.chip input{margin:0;accent-color:var(--turf)}
.x{border:0;background:none;color:var(--muted);font-size:22px;width:36px;height:36px;border-radius:8px}

/* Stats */
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:8px 8px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th{font-weight:600;color:var(--muted)}
th:nth-child(2),td:nth-child(2){text-align:left}
th:first-child,td:first-child{text-align:left}
td.lo{color:var(--danger);font-weight:600}
.tl{display:grid;grid-template-columns:minmax(70px,110px) 1fr;gap:6px 10px;align-items:center;font-size:14px}
.tl .who{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.track{position:relative;height:18px;background:var(--bench-soft);border-radius:4px;overflow:hidden}
.track .seg{position:absolute;top:0;bottom:0;background:var(--on)}
.track .div{position:absolute;top:-2px;bottom:-2px;width:2px;background:var(--bg)}
.track .now{position:absolute;top:0;bottom:0;width:2px;background:var(--sel)}
.tl .axis{grid-column:2;position:relative;height:16px;font-size:12px;color:var(--muted)}
.tl .axis span{position:absolute;transform:translateX(2px)}
.legend{display:flex;gap:14px;font-size:13px;color:var(--muted);margin-top:10px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-1px;margin-right:5px}

.modal{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.45);display:grid;place-items:center;padding:20px}
.modal[hidden]{display:none}
.modal .box{background:var(--surface);border-radius:16px;padding:20px;max-width:360px;width:100%}
.modal p{margin:0 0 16px;font-size:16px}
.modal .row{display:flex;gap:10px;justify-content:flex-end}
.toast{position:fixed;left:50%;bottom:calc(24px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:10px 16px;border-radius:999px;font-size:15px;z-index:60}
.toast[hidden]{display:none}
@media (prefers-reduced-motion: reduce){.pc{transition:none}}
@media (max-width:380px){.clock{font-size:48px}.per{font-size:26px}}
</style>
</head>
<body>
<header>
  <div class="hd">
    <div class="per"><span id="perNum">P1</span><small id="perOf">/ 4</small></div>
    <div class="clockwrap"><div class="clock" id="clock">0:00</div><div class="rem" id="rem"></div></div>
    <div class="state" id="state">Ready</div>
  </div>
  <div class="ctrl">
    <button class="btn primary" id="bStart">Kick-off</button>
    <button class="btn" id="bNext">End P1</button>
    <button class="btn" id="bUndo" aria-label="Undo last change">↶ Undo</button>
  </div>
  <nav class="tabs">
    <button data-tab="squad">Squad</button>
    <button data-tab="match">Match</button>
    <button data-tab="stats">Stats</button>
  </nav>
</header>
<main>
  <section class="tab" id="tab-squad" hidden></section>
  <section class="tab" id="tab-match" hidden></section>
  <section class="tab" id="tab-stats" hidden>
    <div id="statsBody"></div>
    <div class="panel"><button class="btn primary" id="bShare" style="width:100%">Share summary</button></div>
  </section>
</main>
<div class="selbar" id="selbar" hidden><div class="in2"><p id="selText"></p><span id="selBtns"></span></div></div>
<div class="modal" id="modal" hidden><div class="box"><p id="mText"></p><div class="row"><button class="btn" id="mNo">Cancel</button><button class="btn primary" id="mYes">OK</button></div></div></div>
<div class="toast" id="toast" hidden></div>

<script>
(function(){
const KEY='playing-time-v1';
const $=s=>document.querySelector(s);
const uid=()=>Math.random().toString(36).slice(2,10);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function fmt(ms){ms=Math.max(0,Math.round(ms/1000));const m=Math.floor(ms/60),s=ms%60;return m+':'+String(s).padStart(2,'0');}
function freshMatch(){return{period:1,accum:0,runStart:null,base:0,allowOver:false,periodOver:false,started:false,finished:false,onPitch:[],stints:[],log:[],periodStarts:[0]};}
function defaults(){return{settings:{periods:4,periodMin:20,onField:8},players:[],match:freshMatch()};}
function load(){try{const r=localStorage.getItem(KEY);if(r){const s=JSON.parse(r);const d=defaults();return{settings:Object.assign(d.settings,s.settings||{}),players:s.players||[],match:Object.assign(freshMatch(),s.match||{})};}}catch(e){}return defaults();}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}

let S=load();
let tab=S.players.length?'match':'squad';
let sel=null, undoStack=[], wl=null;
const M=()=>S.match;
const N=()=>S.settings.onField;
const plen=()=>S.settings.periodMin*60000;
const total=()=>S.settings.periods*plen();
const byNum=(a,b)=>((parseInt(a.num)||999)-(parseInt(b.num)||999))||a.name.localeCompare(b.name);
const P=id=>S.players.find(p=>p.id===id);
const nameOf=id=>{const p=P(id);return p?(p.num?'#'+p.num+' ':'')+p.name:'?';};

/* ---------- time maths ---------- */
function periodElapsed(){const m=M();return m.accum+(m.runStart?Date.now()-m.runStart:0);}
function gameNow(){return M().base+periodElapsed();}
function playedMs(id,period){const g=gameNow();let t=0;for(const st of M().stints){if(st.pid!==id)continue;if(period&&st.period!==period)continue;t+=(st.e==null?g:st.e)-st.s;}return t;}
function openStint(id){return M().stints.find(st=>st.pid===id&&st.e==null);}
function lastOff(id){let e=0;for(const st of M().stints)if(st.pid===id&&st.e!=null&&st.e>e)e=st.e;return e;}
function fair(){
  const avail=S.players.filter(p=>p.avail);
  const pinned=avail.filter(p=>p.pin), pool=avail.filter(p=>!p.pin);
  const slots=Math.max(0,N()-pinned.length);
  const ratio=pool.length?Math.min(1,slots/pool.length):0;
  return{ratio,target:total()*ratio,pool,slots};
}
const targetOf=(p,f)=>p.pin?total():(f||fair()).target;

/* ---------- actions ---------- */
function snap(){undoStack.push(JSON.stringify({onPitch:M().onPitch,stints:M().stints,log:M().log}));if(undoStack.length>30)undoStack.shift();}
function undo(){const s=undoStack.pop();if(!s)return;Object.assign(M(),JSON.parse(s));sel=null;save();render();toast('Undone');}
function logE(txt){const m=M();m.log.push({p:m.period,pt:periodElapsed(),txt});}
function _on(id){const m=M();if(m.onPitch.includes(id))return;m.onPitch.push(id);m.stints.push({pid:id,period:m.period,s:gameNow(),e:null});}
function _off(id){const m=M(),g=gameNow();m.stints.forEach(st=>{if(st.pid===id&&st.e==null)st.e=g;});m.stints=m.stints.filter(st=>!(st.e!=null&&st.e<=st.s));m.onPitch=m.onPitch.filter(x=>x!==id);}
function putOn(id){snap();_on(id);if(M().started)logE('In: '+nameOf(id));sel=null;save();render();}
function benchIt(id){snap();_off(id);if(M().started)logE('Out: '+nameOf(id));sel=null;save();render();}
function swap(out,inn){snap();_off(out);_on(inn);if(M().started)logE(nameOf(inn)+' on for '+nameOf(out));sel=null;save();render();}

function start(){
  unlockAudio();
  const m=M();if(m.finished)return;
  if(m.runStart){pause();return;}
  if(m.accum===0){
    const bench=S.players.filter(p=>p.avail&&!m.onPitch.includes(p.id)).sort(byNum).map(p=>nameOf(p.id));
    logE('Start of P'+m.period+'. Bench: '+(bench.join(', ')||'nobody'));
    m.started=true;
  }
  m.allowOver=m.accum>=plen();m.periodOver=false;m.runStart=Date.now();
  save();render();wake();
}
function pause(){const m=M();if(!m.runStart)return;m.accum+=Date.now()-m.runStart;m.runStart=null;save();render();unwake();}
function endPeriod(){
  const m=M();if(m.finished)return;
  if(m.runStart){m.accum+=Date.now()-m.runStart;m.runStart=null;unwake();}
  const end=gameNow();
  m.stints.forEach(st=>{if(st.e==null)st.e=end;});
  m.stints=m.stints.filter(st=>st.e>st.s);
  logE('End of P'+m.period);
  undoStack=[];sel=null;m.periodOver=false;
  if(m.period>=S.settings.periods){m.finished=true;m.base=end;m.accum=0;}
  else{m.period++;m.base=end;m.accum=0;m.periodStarts.push(end);m.onPitch.forEach(id=>m.stints.push({pid:id,period:m.period,s:end,e:null}));}
  save();render();
  if(m.finished){tab='stats';render();}
}
function autoLineup(){
  const m=M();if(m.runStart||m.finished)return;
  const avail=S.players.filter(p=>p.avail);
  const pinned=avail.filter(p=>p.pin).sort(byNum);
  const pool=avail.filter(p=>!p.pin).sort((a,b)=>(playedMs(a.id)-playedMs(b.id))||((m.onPitch.includes(a.id)?1:0)-(m.onPitch.includes(b.id)?1:0))||byNum(a,b));
  const pick=[...pinned,...pool].slice(0,N()).map(p=>p.id);
  snap();
  m.onPitch.slice().forEach(id=>{if(!pick.includes(id))_off(id);});
  pick.forEach(id=>_on(id));
  if(m.started)logE('Lineup set for P'+m.period+'. Bench: '+(avail.filter(p=>!pick.includes(p.id)).sort(byNum).map(p=>nameOf(p.id)).join(', ')||'nobody'));
  sel=null;save();render();toast('Lineup picked');
}
function tapPlayer(id){
  const m=M();if(m.finished)return;
  const onP=m.onPitch.includes(id);
  if(sel===null){
    if(!onP&&m.onPitch.length<N()){putOn(id);return;}
    sel=id;render();return;
  }
  if(sel===id){sel=null;render();return;}
  const selOn=m.onPitch.includes(sel);
  if(selOn!==onP){swap(selOn?sel:id,selOn?id:sel);return;}
  sel=id;render();
}

/* ---------- helpers ---------- */
async function wake(){try{if('wakeLock' in navigator&&M().runStart&&!wl){wl=await navigator.wakeLock.request('screen');wl.addEventListener('release',()=>{wl=null;});}}catch(e){}}
function unwake(){try{if(wl){wl.release();wl=null;}}catch(e){}}
let actx=null;
function unlockAudio(){try{if(navigator.audioSession)navigator.audioSession.type='playback';const C=window.AudioContext||window.webkitAudioContext;if(!C)return;if(!actx)actx=new C();if(actx.state==='suspended')actx.resume();}catch(e){}}
function beep(){try{if(!actx)return;const t0=actx.currentTime+0.05;[0,0.35,0.7].forEach((d,i)=>{const o=actx.createOscillator(),g=actx.createGain();o.type='square';o.frequency.value=i===2?1320:880;const len=i===2?0.6:0.25;g.gain.setValueAtTime(0.0001,t0+d);g.gain.exponentialRampToValueAtTime(0.35,t0+d+0.02);g.gain.exponentialRampToValueAtTime(0.0001,t0+d+len);o.connect(g);g.connect(actx.destination);o.start(t0+d);o.stop(t0+d+len+0.05);});}catch(e){}}
function buzz(){try{navigator.vibrate&&navigator.vibrate([400,150,400]);}catch(e){}beep();}
let toastT;function toast(t){const el=$('#toast');el.textContent=t;el.hidden=false;clearTimeout(toastT);toastT=setTimeout(()=>el.hidden=true,1800);}
let confirmCb=null;
function ask(text,yesLabel,cb){$('#mText').textContent=text;$('#mYes').textContent=yesLabel||'OK';confirmCb=cb;$('#modal').hidden=false;}
$('#mNo').onclick=()=>{$('#modal').hidden=true;confirmCb=null;};
$('#mYes').onclick=()=>{$('#modal').hidden=true;const c=confirmCb;confirmCb=null;c&&c();};

/* ---------- render ---------- */
function render(){
  renderHeader();
  document.querySelectorAll('.tabs button').forEach(b=>b.classList.toggle('act',b.dataset.tab===tab));
  ['squad','match','stats'].forEach(t=>$('#tab-'+t).hidden=t!==tab);
  if(tab==='squad')renderSquad();
  if(tab==='match')renderMatch();
  if(tab==='stats')renderStats();
  renderSelbar();
  updateLive();
}
function renderHeader(){
  const m=M(),st=S.settings;
  $('#perNum').textContent=m.finished?'FT':'P'+m.period;
  $('#perOf').textContent=m.finished?'':'/ '+st.periods;
  const bS=$('#bStart'),bN=$('#bNext');
  bS.disabled=m.finished;
  bS.textContent=m.finished?'Full time':m.runStart?'Pause':m.accum===0?(m.period===1?'Kick-off':'Start P'+m.period):m.periodOver?'Play extra time':'Resume';
  bN.disabled=m.finished||(!m.started);
  bN.textContent=m.period>=st.periods?'End match':'End P'+m.period;
  bN.classList.toggle('primary',m.periodOver);
  bS.classList.toggle('primary',!m.periodOver);
  $('#bUndo').disabled=!undoStack.length;
  const s=$('#state');
  s.textContent=m.finished?'Full time':m.runStart?'Live':m.periodOver?'Time up':m.started?(m.accum===0?'Break':'Paused'):'Ready';
  s.classList.toggle('live',!!m.runStart);
}
function tickHeader(){
  const m=M(),pe=periodElapsed();
  $('#clock').textContent=m.finished?fmt(m.base):fmt(pe);
  $('#rem').textContent=m.finished?'total played':pe>plen()?'+'+fmt(pe-plen())+' over':fmt(plen()-pe)+' left';
}
function card(p,onP){
  return `<button class="pc ${onP?'on':'bn'}${sel===p.id?' sel':''}" data-pid="${p.id}">
    <span class="pc-top"><span class="num">${esc(p.num||'–')}</span><span class="nm">${esc(p.name)}</span>${p.pin?'<span title="Plays full game">📌</span>':''}</span>
    <span class="pc-mid"><span class="big" data-t="played" data-id="${p.id}"></span><span class="tgt">of ${fmt(targetOf(p))}</span></span>
    <span class="bar"><i data-t="bar" data-id="${p.id}"></i></span>
    <span class="pc-bot"><span data-t="stint" data-id="${p.id}"></span><span data-t="need" data-id="${p.id}"></span></span>
  </button>`;
}
function renderMatch(){
  const el=$('#tab-match'),m=M(),f=fair();
  if(!S.players.length){el.innerHTML='<div class="empty"><p>No players yet.</p><button class="btn primary" data-tab="squad">Add your squad</button></div>';return;}
  const onP=m.onPitch.map(P).filter(Boolean).sort((a,b)=>playedMs(b.id)-playedMs(a.id));
  const bench=S.players.filter(p=>p.avail&&!m.onPitch.includes(p.id)).sort((a,b)=>(targetOf(b,f)-playedMs(b.id))-(targetOf(a,f)-playedMs(a.id))||byNum(a,b));
  const absent=S.players.filter(p=>!p.avail);
  let h='';
  if(m.finished)h+='<div class="note">Full time. The <b>Stats</b> tab has the minutes per player and per period.</div>';
  else{
    if(m.periodOver)h+=`<div class="note warn"><b>Time up for P${m.period}.</b> Tap “${m.period>=S.settings.periods?'End match':'End P'+m.period}”, then make your changes for the next period.</div>`;
    if(onP.length!==N())h+=`<div class="note warn"><b>${onP.length} of ${N()}</b> on the pitch. ${onP.length<N()?'Tap a bench player to send them on.':'Move someone to the bench.'}</div>`;
    else if(!m.started)h+='<div class="note">Tap a player on the pitch, then a bench player, to swap them. Tap Kick-off when the game starts.</div>';
  }
  // suggestion
  if(m.started&&!m.finished&&onP.length===N()){
    const g=gameNow(),exp=g*f.ratio,behind=p=>exp-playedMs(p.id);
    const bc=bench.filter(p=>!p.pin),pc=onP.filter(p=>!p.pin);
    if(bc.length&&pc.length){
      const bi=bc.reduce((a,b)=>behind(b)>behind(a)?b:a),po=pc.reduce((a,b)=>behind(b)<behind(a)?b:a);
      const gap=behind(bi)-behind(po);
      if(gap>60000)h+=`<div class="sugg"><div class="txt">Fairest change now: <span class="in">${esc(nameOf(bi.id))}</span> on for <span class="out">${esc(nameOf(po.id))}</span><small>${esc(bi.name)} has played ${fmt(gap)} less than ${esc(po.name)}</small></div><button class="btn primary" data-swap="${po.id}|${bi.id}">Make change</button></div>`;
    }
  }
  if(!m.runStart&&!m.finished&&S.players.some(p=>p.avail))
    h+=`<button class="btn" data-act="auto" style="width:100%;margin-top:4px">${m.started?'Pick fairest lineup for P'+m.period:'Pick a starting lineup for me'}</button>`;
  h+=`<h3>On the pitch <span>${onP.length} / ${N()}</span></h3><div class="grid">${onP.map(p=>card(p,true)).join('')||'<p class="hint">Nobody yet.</p>'}</div>`;
  h+=`<h3>Bench <span>most time needed first</span></h3><div class="grid">${bench.map(p=>card(p,false)).join('')||'<p class="hint">Bench is empty.</p>'}</div>`;
  if(absent.length)h+=`<p class="absent">Not here today: ${absent.sort(byNum).map(p=>esc(p.name)).join(', ')}</p>`;
  if(m.log.length){
    h+=`<h3>Latest events</h3><div class="panel"><ul class="log">${m.log.slice(-6).reverse().map(logRow).join('')}</ul></div>`;
  }
  el.innerHTML=h;
}
const logRow=e=>`<li><time>P${e.p} ${fmt(e.pt)}</time><span>${esc(e.txt)}</span></li>`;
function renderSelbar(){
  const bar=$('#selbar');
  if(sel===null||tab!=='match'||!P(sel)){bar.hidden=true;return;}
  const onP=M().onPitch.includes(sel);
  $('#selText').innerHTML=onP?`<b>${esc(P(sel).name)}</b> selected. Tap a bench player to swap.`:`<b>${esc(P(sel).name)}</b> selected. Tap a player on the pitch to swap.`;
  $('#selBtns').innerHTML=(onP?`<button class="btn" data-act="tobench">Move to bench</button> `:'')+`<button class="btn" data-act="cancelsel">Cancel</button>`;
  bar.hidden=false;
}
function stepper(k,label,v){return `<div class="step"><span>${label}</span><div><button data-step="${k}" data-d="-1" aria-label="Less">−</button><b>${v}</b><button data-step="${k}" data-d="1" aria-label="More">+</button></div></div>`;}
function renderSquad(){
  const st=S.settings,f=fair(),avail=S.players.filter(p=>p.avail);
  let hint='Add players to see each player’s fair share.';
  if(avail.length){
    if(f.pool.length<=f.slots)hint=`Everyone can play the whole game (${fmt(total())}).`;
    else hint=`${f.pool.length} players rotating for ${f.slots} places: fair share is about <b>${fmt(f.target)}</b> each, out of ${fmt(total())} (${Math.round(f.ratio*100)}%).`;
  }
  const rows=S.players.slice().sort(byNum).map(p=>`<li class="${p.avail?'':'off'}"><span class="num">${esc(p.num||'–')}</span><span class="nm">${esc(p.name)}</span>
    <label class="chip"><input type="checkbox" data-avail="${p.id}" ${p.avail?'checked':''}>Here</label>
    <label class="chip" title="Plays the full game"><input type="checkbox" data-pin="${p.id}" ${p.pin?'checked':''}>📌</label>
    <button class="x" data-del="${p.id}" aria-label="Remove ${esc(p.name)}">×</button></li>`).join('');
  $('#tab-squad').innerHTML=`
  <div class="panel"><h2>Match format</h2>
    <div class="fmt">${stepper('periods','Periods',st.periods)}${stepper('periodMin','Minutes each',st.periodMin)}${stepper('onField','Players on pitch',st.onField)}</div>
    <p class="hint">${hint}</p></div>
  <div class="panel"><h2>Add players</h2>
    <div class="addrow"><input type="text" id="inNum" inputmode="numeric" placeholder="#" maxlength="3" aria-label="Shirt number"><input type="text" id="inName" placeholder="Player name" aria-label="Player name" enterkeyhint="done"><button class="btn primary" data-act="add">Add</button></div>
    <details><summary>Paste a whole list</summary><textarea id="inBulk" rows="6" placeholder="One player per line, number first if you like:&#10;1 Sam&#10;7 Rayan&#10;10 Adam"></textarea><button class="btn" data-act="bulk">Add all</button></details>
  </div>
  <div class="panel"><h2>Squad: ${avail.length} here, ${S.players.length} total</h2>
    ${rows?`<ul class="roster">${rows}</ul>`:'<p class="hint">No players yet.</p>'}
    <p class="hint">Untick “Here” for anyone absent or injured, and they drop out of the fair-share maths. 📌 marks someone who plays the whole game, like a keeper.</p></div>
  <div class="panel"><button class="btn danger" data-act="reset" style="width:100%">Start a new match (keeps the squad)</button></div>`;
}
function renderStats(){
  const body=$('#statsBody'),m=M(),f=fair(),g=gameNow(),np=S.settings.periods;
  if(!S.players.length){body.innerHTML='<div class="empty">No players yet.</div>';return;}
  const rows=S.players.slice().sort(byNum);
  const exp=g*f.ratio;
  let pc='';for(let i=1;i<=np;i++)pc+=`<th>P${i}</th>`;
  const tr=rows.map(p=>{
    const pl=playedMs(p.id);const low=p.avail&&!p.pin&&m.started&&exp-pl>120000;
    let per='';for(let i=1;i<=np;i++){const v=playedMs(p.id,i);per+=`<td>${v?fmt(v):'–'}</td>`;}
    return `<tr><td>${esc(p.num||'')}</td><td>${esc(p.name)}${p.pin?' 📌':''}${p.avail?'':' <small>(absent)</small>'}</td><td class="${low?'lo':''}">${fmt(pl)}</td><td>${p.avail?fmt(Math.max(0,g-pl)):'–'}</td><td>${p.avail?fmt(targetOf(p,f)):'–'}</td>${per}</tr>`;
  }).join('');
  // timeline
  const scale=Math.max(total(),g)||1;
  const starts=m.periodStarts.slice();
  while(starts.length<np)starts.push(starts[starts.length-1]+plen());
  const divs=starts.slice(1).map(s=>`<span class="div" style="left:${s/scale*100}%"></span>`).join('');
  const axis=starts.map((s,i)=>`<span style="left:${s/scale*100}%">P${i+1}</span>`).join('');
  const tl=rows.filter(p=>p.avail||m.stints.some(st=>st.pid===p.id)).map(p=>{
    const segs=m.stints.filter(st=>st.pid===p.id).map(st=>{const e=st.e==null?g:st.e;return `<span class="seg" style="left:${st.s/scale*100}%;width:${Math.max(0,e-st.s)/scale*100}%"></span>`;}).join('');
    const now=m.started&&!m.finished?`<span class="now" style="left:${g/scale*100}%"></span>`:'';
    return `<span class="who">${esc(p.num?p.num+' ':'')}${esc(p.name)}</span><div class="track">${segs}${divs}${now}</div>`;
  }).join('');
  body.innerHTML=`
  <div class="panel"><h2>Minutes per player</h2>
    <div class="scroll"><table><thead><tr><th>#</th><th>Player</th><th>Played</th><th>Bench</th><th>Fair share</th>${pc}</tr></thead><tbody>${tr}</tbody></table></div>
    <p class="hint">Red means more than 2 minutes behind where they should be by now.</p></div>
  <div class="panel"><h2>Who was on, who was on the bench</h2>
    <div class="tl">${tl}<div class="axis">${axis}</div></div>
    <div class="legend"><span><i style="background:var(--on)"></i>On the pitch</span><span><i style="background:var(--bench-soft);outline:1px solid var(--line)"></i>Bench</span></div></div>
  ${m.log.length?`<div class="panel"><h2>Match log</h2><ul class="log">${m.log.map(logRow).join('')}</ul></div>`:''}`;
}
function updateLive(){
  tickHeader();
  const g=gameNow(),f=fair(),m=M();
  document.querySelectorAll('[data-t]').forEach(el=>{
    const id=el.dataset.id,p=P(id);if(!p)return;
    const pl=playedMs(id),t=targetOf(p,f);
    switch(el.dataset.t){
      case 'played':el.textContent=fmt(pl);break;
      case 'bar':el.style.width=Math.min(100,t?pl/t*100:0)+'%';break;
      case 'need':{const n=t-pl;if(n>500){el.textContent=fmt(n)+' to go';el.className='';}else{el.textContent='✓ fair share';el.className='ok';}break;}
      case 'stint':{if(m.onPitch.includes(id)){const st=openStint(id);el.textContent=st&&m.started?'on '+fmt(g-st.s):'';}else el.textContent=m.started&&!m.finished?'off '+fmt(g-lastOff(id)):'';break;}
    }
  });
}

/* ---------- events ---------- */
function addPlayer(num,name){name=name.trim();if(!name)return false;S.players.push({id:uid(),num:String(num||'').trim(),name,avail:true,pin:false});return true;}
document.addEventListener('click',e=>{
  const t=e.target.closest('button');if(!t)return;
  if(t.dataset.tab){tab=t.dataset.tab;sel=null;render();window.scrollTo(0,0);return;}
  if(t.dataset.pid){tapPlayer(t.dataset.pid);return;}
  if(t.dataset.swap){const[o,i]=t.dataset.swap.split('|');swap(o,i);return;}
  if(t.dataset.step){
    const k=t.dataset.step,d=+t.dataset.d,st=S.settings;
    const lim={periods:[Math.max(1,M().period),8],periodMin:[1,60],onField:[1,11]}[k];
    st[k]=Math.min(lim[1],Math.max(lim[0],st[k]+d));save();render();return;
  }
  if(t.dataset.del){const id=t.dataset.del;ask('Remove '+P(id).name+' from the squad?','Remove',()=>{if(M().onPitch.includes(id))_off(id);S.players=S.players.filter(p=>p.id!==id);save();render();});return;}
  switch(t.dataset.act){
    case 'add':{if(addPlayer($('#inNum').value,$('#inName').value)){save();render();$('#inName').focus();}break;}
    case 'bulk':{let n=0;$('#inBulk').value.split(/\n+/).forEach(l=>{const mm=l.match(/^\s*#?(\d{1,3})?[\s.\-:)]*(.*?)\s*$/);if(mm&&mm[2]&&addPlayer(mm[1],mm[2]))n++;});save();render();toast(n+' players added');break;}
    case 'reset':ask('Start a new match? Times and the log are cleared; the squad stays.','New match',()=>{unwake();S.match=freshMatch();undoStack=[];sel=null;tab='match';save();render();});break;
    case 'auto':autoLineup();break;
    case 'tobench':if(sel)benchIt(sel);break;
    case 'cancelsel':sel=null;render();break;
  }
});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.target.id==='inName'||e.target.id==='inNum')){e.preventDefault();if(addPlayer($('#inNum').value,$('#inName').value)){save();render();const n=$('#inName');n&&n.focus();}}});
document.addEventListener('change',e=>{
  const t=e.target;
  if(t.dataset.avail){const p=P(t.dataset.avail);p.avail=t.checked;if(!p.avail&&M().onPitch.includes(p.id)){_off(p.id);if(M().started)logE('Out (unavailable): '+nameOf(p.id));}save();render();}
  if(t.dataset.pin){P(t.dataset.pin).pin=t.checked;save();render();}
});
$('#bStart').onclick=start;
$('#bNext').onclick=()=>{
  const m=M(),last=m.period>=S.settings.periods;
  if(periodElapsed()<plen()-1000)ask((last?'End the match':'End P'+m.period)+' now? Only '+fmt(periodElapsed())+' of '+fmt(plen())+' played.',last?'End match':'End period',endPeriod);
  else endPeriod();
};
$('#bUndo').onclick=undo;
$('#bShare').onclick=async()=>{
  const m=M(),f=fair();
  const head=m.finished?'Playing time, full match ('+fmt(gameNow())+')':'Playing time after P'+m.period+' '+fmt(periodElapsed());
  const lines=S.players.filter(p=>p.avail||playedMs(p.id)>0).sort(byNum).map(p=>{
    const per=[];for(let i=1;i<=S.settings.periods;i++){const v=playedMs(p.id,i);if(v)per.push('P'+i+' '+fmt(v));}
    return (p.num?'#'+p.num+' ':'')+p.name+': '+fmt(playedMs(p.id))+(per.length?' ('+per.join(', ')+')':'');
  });
  const text=head+'\n'+lines.join('\n');
  try{if(navigator.share){await navigator.share({text});return;}}catch(e){if(e&&e.name==='AbortError')return;}
  try{await navigator.clipboard.writeText(text);toast('Summary copied');}
  catch(e){const ta=document.createElement('textarea');ta.value=text;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');toast('Summary copied');}catch(_){toast('Copy not available here');}ta.remove();}
};
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'){wake();render();}});

/* ---------- tick ---------- */
let statsTick=0;
setInterval(()=>{
  const m=M();
  if(m.runStart&&!m.allowOver&&periodElapsed()>=plen()){
    m.accum=plen();m.runStart=null;m.periodOver=true;logE('Time up');buzz();unwake();save();render();return;
  }
  updateLive();
  if(tab==='stats'&&m.runStart&&++statsTick%4===0)renderStats();
},500);
render();
if(M().runStart)wake();
document.addEventListener('pointerdown',unlockAudio,{once:true});
if('serviceWorker' in navigator){window.addEventListener('load',()=>{navigator.serviceWorker.register('sw.js').catch(()=>{});});}
})();
</script>
</body>
</html>
```

### `manifest.json`

```json
{
  "name": "Playing Time",
  "short_name": "Playing Time",
  "description": "Track and fairly share playing time in youth soccer matches.",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#0f4d32",
  "theme_color": "#0f4d32",
  "icons": [
    { "src": "icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "icon-512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
```

### `sw.js`

```javascript
// Bump this version whenever you change index.html, so phones pick up the update.
const CACHE = 'playing-time-v1';
const FONTS = 'playing-time-fonts';
const SHELL = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE && k !== FONTS).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // App files: serve from cache instantly (works offline), refresh in the background.
  if (url.origin === self.location.origin) {
    e.respondWith(caches.open(CACHE).then(async c => {
      const key = req.mode === 'navigate' ? './index.html' : req;
      const hit = await c.match(key, { ignoreSearch: true });
      const net = fetch(req).then(r => { if (r && r.ok) c.put(key, r.clone()); return r; }).catch(() => null);
      if (hit) { e.waitUntil(net); return hit; }
      return (await net) || new Response('Offline', { status: 503 });
    }));
    return;
  }

  // Google Fonts: cache after first load so they also work offline.
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    e.respondWith(caches.open(FONTS).then(async c => {
      const hit = await c.match(req);
      if (hit) return hit;
      try { const r = await fetch(req); c.put(req, r.clone()); return r; }
      catch (err) { return Response.error(); }
    }));
  }
});
```

### `generate_icons.py`

```python
# Regenerates icon-512.png, icon-192.png and apple-touch-icon.png (requires Pillow: pip install pillow)
from PIL import Image, ImageDraw

def icon(size, path):
    S = size * 4
    im = Image.new('RGB', (S, S), '#0f4d32')
    d = ImageDraw.Draw(im)
    w = S // 8
    for i in range(0, 8, 2):                      # mowing stripes
        d.rectangle([i * w, 0, (i + 1) * w, S], fill='#11573a')
    c = S / 2; chalk = '#f4f7f3'; lw = int(S * 0.035)
    d.line([(c, S * 0.12), (c, S * 0.88)], fill=chalk, width=lw)   # halfway line
    r = S * 0.26
    d.ellipse([c - r, c - r, c + r, c + r], outline=chalk, width=lw)  # centre circle
    r2 = S * 0.17
    d.ellipse([c - r2, c - r2, c + r2, c + r2], fill='#f2b632')       # amber clock
    hw = int(S * 0.03)
    d.line([(c, c), (c, c - r2 * 0.72)], fill='#0f4d32', width=hw)
    d.line([(c, c), (c + r2 * 0.55, c + r2 * 0.18)], fill='#0f4d32', width=hw)
    d.ellipse([c - hw, c - hw, c + hw, c + hw], fill='#0f4d32')
    im.resize((size, size), Image.LANCZOS).save(path)

icon(512, 'icon-512.png')
icon(192, 'icon-192.png')
icon(180, 'apple-touch-icon.png')
```

### `README.md`

```markdown
# Playing Time

A small offline web app (PWA) to track and fairly share playing time during youth soccer matches.

Open the GitHub Pages link on your phone and add it to your home screen.
Squad and match data stay on the phone (browser storage); nothing is sent anywhere.

When you change `index.html`, bump `CACHE` in `sw.js` (e.g. `playing-time-v2`) so installed phones get the update.
```
