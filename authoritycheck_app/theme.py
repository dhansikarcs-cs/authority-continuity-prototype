"""Visual system for AuthorityCheck. Presentation only — no authorization logic.

The visual language is adapted from the TKS ML & AI Society workspace: compact
charcoal shell, violet accent, Manrope headings, DM Sans body copy and calm
panel borders rather than heavy gradients or decorative glow.
"""

from __future__ import annotations

import html

CSS = """
<style>
@import url("https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap");

:root {
  color-scheme: dark;
  --bg: #111214;
  --sidebar: #141517;
  --surface: #191a1d;
  --surface-raised: #1d1e21;
  --surface-hover: #222326;
  --border: #292a2e;
  --border-soft: #242529;
  --text: #f0f0f2;
  --text-secondary: #a0a1a8;
  --muted: #72747c;
  --muted-2: #85868d;
  --accent: #a99af5;
  --accent-strong: #9a87f4;
  --accent-wash: rgba(169,154,245,.11);
  --accent-line: rgba(169,154,245,.34);
  --ok: #83c9a2;
  --ok-soft: rgba(131,201,162,.12);
  --warn: #e7b46b;
  --warn-soft: rgba(231,180,107,.12);
  --bad: #e58b98;
  --bad-soft: rgba(229,139,152,.12);
  --info: #8fb7e4;
  --info-soft: rgba(143,183,228,.12);
  --shadow: 0 16px 45px rgba(0,0,0,.22);
}

* { box-sizing: border-box; }
html { min-width:320px; background:var(--bg); }
html, body, [class*="css"] {
  font-family:"DM Sans", Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size:13px;
  line-height:1.5;
}
body { margin:0; background:var(--bg); color:var(--text); -webkit-font-smoothing:antialiased; }
button, input { font:inherit; }
button { color:inherit; }
a { color:inherit; text-decoration:none; }
.stApp { background:var(--bg); color:var(--text); }
.block-container { padding:0 42px 40px 42px; max-width:1184px; margin-left:auto; margin-right:auto; }
::-webkit-scrollbar { width:8px; height:8px; }
::-webkit-scrollbar-track { background:transparent; }
::-webkit-scrollbar-thumb { background:#303136; border-radius:99px; }
::-webkit-scrollbar-thumb:hover { background:#43444a; }

/* Sidebar — fixed compact workspace rail */
section[data-testid="stSidebar"] {
  width:242px!important;
  flex:0 0 242px!important;
  background:var(--sidebar);
  color:var(--text)!important;
  border-right:1px solid var(--border-soft);
}
section[data-testid="stSidebar"] .block-container { padding:14px 12px 14px 12px; max-width:none; }
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-top:0; }
[data-testid="stSidebarCollapseButton"], [data-testid="stSidebarResizer"] { display:none!important; }
[data-testid="stDeployButton"], button[data-testid="stBaseButton-header"] { display:none!important; }

.brand { padding:0 7px 10px 7px; margin-bottom:2px; border-bottom:none; }
.brand-row { display:flex; align-items:center; gap:10px; }
.brand-mark {
  width:31px; height:31px; flex:0 0 31px; border-radius:9px;
  background:#262237; border:1px solid #39334f; color:#c6bcff;
  display:flex; align-items:center; justify-content:center;
  font:700 11px "Manrope", sans-serif; letter-spacing:-.4px;
}
.brand-name { color:var(--text); font:700 13px "Manrope", sans-serif; letter-spacing:-.25px; }
.brand-sub { margin:2px 0 0 41px; color:#888991; font-size:13px; line-height:1.35; }
.prototype-tag {
  display:inline-flex; margin:8px 0 0 41px; padding:3px 7px;
  border:1px solid #39334f; border-radius:4px; background:#211f28;
  color:#b6a9f8; font-size:12px; font-weight:700; letter-spacing:.45px;
}

.workspace-switch {
  width:100%; display:flex; align-items:center; gap:9px; padding:9px;
  border:1px solid var(--border); border-radius:8px; background:var(--surface);
}
.workspace-avatar {
  width:27px; height:27px; flex:0 0 27px; border-radius:6px;
  background:#2d2c3e; color:#cdc5ff; display:grid; place-items:center;
  font:700 12px "Manrope", sans-serif;
}
.workspace-copy { display:flex; flex-direction:column; gap:3px; min-width:0; flex:1; }
.workspace-copy strong { color:var(--text); font-size:13px; font-weight:600; }
.workspace-copy small { color:var(--muted); font-size:13px; }
.muted-icon { color:#777981; font-size:15px; }

.nav-caption {
  margin:14px 10px 6px 10px; color:#70727a; font-size:12px!important;
  font-weight:700!important; letter-spacing:1.1px!important;
  text-transform:uppercase!important;
}
section[data-testid="stSidebar"] .stRadio label {
  position:relative; min-height:34px; padding:0 10px 0 34px!important;
  border-radius:6px; color:#a2a3aa; font-size:12px; font-weight:500;
  display:flex; align-items:center; transition:color .15s, background .15s;
}
section[data-testid="stSidebar"] .stRadio label * { color:inherit!important; }
section[data-testid="stSidebar"] .stRadio label:has([aria-checked="true"]) * { color:#e6e0ff!important; }
section[data-testid="stSidebar"] .stRadio label::before {
  position:absolute; left:10px; top:50%; transform:translateY(-50%);
  width:15px; text-align:center; color:#777981; font-size:12px; line-height:1;
}
section[data-testid="stSidebar"] .stRadio label:nth-of-type(1)::before { content:"◈"; }
section[data-testid="stSidebar"] .stRadio label:nth-of-type(2)::before { content:"◎"; }
section[data-testid="stSidebar"] .stRadio label:nth-of-type(3)::before { content:"▤"; }
section[data-testid="stSidebar"] .stRadio label:nth-of-type(4)::before { content:"⌁"; }
section[data-testid="stSidebar"] .stRadio label:nth-of-type(5)::before { content:"◷"; }
section[data-testid="stSidebar"] .stRadio label:nth-of-type(6)::before { content:"☷"; }
section[data-testid="stSidebar"] .stRadio label:nth-of-type(7)::before { content:"◇"; }
section[data-testid="stSidebar"] .stRadio label:hover { color:#e4e4e8; background:var(--surface-hover); }
section[data-testid="stSidebar"] .stRadio label:hover::before { color:#b9adff; }
section[data-testid="stSidebar"] .stRadio label:has([aria-checked="true"]),
section[data-testid="stSidebar"] .stRadio [aria-checked="true"] {
  color:#e6e0ff; background:#252238;
}
section[data-testid="stSidebar"] .stRadio label:has([aria-checked="true"])::before,
section[data-testid="stSidebar"] .stRadio [aria-checked="true"]::before { color:#b9adff; }
section[data-testid="stSidebar"] .stRadio label:has([aria-checked="true"])::after {
  position:absolute; top:8px; bottom:8px; left:-12px; width:2px;
  border-radius:0 2px 2px 0; background:#a797f5; content:"";
}

.sidebar-status {
  padding:12px 11px 11px; margin:14px 0 0 0;
  border:1px solid var(--border); border-radius:8px; background:#191a1c;
}
.sidebar-status .label {
  color:#81828a; font-size:12px; font-weight:700; letter-spacing:.9px; text-transform:uppercase;
}
.sidebar-status .rows { display:grid; grid-template-columns:1fr auto; gap:4px 8px; margin-top:9px; font-size:13px; }
.sidebar-status .rows span:nth-child(odd) { color:#85868d; }
.sidebar-status .rows span:nth-child(even) { color:#e5e4e8; font-family:"SFMono-Regular", Consolas, monospace; }
.mini-progress { height:3px; margin-top:10px; background:#303136; border-radius:3px; overflow:hidden; }
.mini-progress span { display:block; height:100%; border-radius:inherit; background:#a494f2; }
.week-mini-foot { display:flex; justify-content:space-between; margin-top:7px; color:#85868d; font-size:12px; }
.sidebar-foot {
  margin-top:14px; padding:10px 5px 0 5px; border-top:1px solid var(--border-soft);
  color:#777981; font-size:12px; line-height:1.6;
}
.profile-row {
  display:flex; align-items:center; gap:9px; padding:10px 5px 0 5px;
  margin-top:8px; border-top:1px solid var(--border-soft);
}
.profile-avatar {
  width:28px; height:28px; flex:0 0 28px; border-radius:50%;
  display:grid; place-items:center; color:#e9e4ff;
  background:linear-gradient(145deg,#62578f,#39324f);
  border:1px solid #51486c; font-size:12px; font-weight:700;
}
.profile-copy { display:flex; flex-direction:column; gap:3px; min-width:0; }
.profile-copy strong { color:var(--text); font-size:12px; font-weight:600; }
.profile-copy small { color:#777981; font-size:12px; }

/* Top bar */
.topbar { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:0 0 12px 0; border-bottom:1px solid var(--border-soft); margin:0 0 14px 0; }
.topbar-left { min-width:0; }
.crumb { display:flex; align-items:center; gap:7px; color:#7d7e85; font-size:13px; }
.crumb .sep { color:#55565d; }
.crumb strong { color:#d9d9de; font-weight:500; }
.topbar h1 { margin:4px 0 0 0; font:600 22px "Manrope", sans-serif; letter-spacing:-.55px; color:var(--text); }
.topbar-left { min-height:57px; display:flex; flex-direction:column; justify-content:center; border-bottom:1px solid var(--border-soft); margin-bottom:14px; }
.topbar-right { min-height:57px; display:flex; align-items:center; justify-content:flex-end; gap:9px; flex-wrap:wrap; border-bottom:1px solid var(--border-soft); margin-bottom:14px; }
.status-dot { display:inline-block; width:6px; height:6px; border-radius:50%; background:#95caa6; box-shadow:0 0 0 3px rgba(149,202,166,.12); margin-right:6px; }

/* Hero */
.hero {
  min-height:231px; position:relative; overflow:hidden;
  display:flex; align-items:center; padding:27px 32px;
  border:1px solid #35313f; border-radius:10px;
  background:radial-gradient(ellipse at 77% 45%, #282434 0, #201e28 29%, #1a1a1e 69%);
  margin:18px 0 14px 0;
}
.hero-content { position:relative; z-index:2; width:min(570px,66%); }
.hero-kicker { display:flex; align-items:center; gap:7px; margin-bottom:12px; color:#b6a9f8; font-size:13px; font-weight:700; letter-spacing:1.1px; }
.hero-kicker-dot { width:5px; height:5px; border-radius:50%; background:#a798f3; }
.hero-kicker .sep { color:#625d70; }
.hero h2 { margin:0; color:var(--text); font:600 25px "Manrope", sans-serif; letter-spacing:-.65px; }
.hero p { max-width:560px; margin:9px 0 14px; color:#aaa8b1; font-size:14px; line-height:1.7; }
.hero-meta { display:flex; align-items:center; gap:9px; flex-wrap:wrap; color:#aaa9b1; font-size:12px; }
.hero-art { width:340px; height:220px; position:absolute; top:7px; right:28px; opacity:.89; pointer-events:none; }
.art-grid { position:absolute; inset:15px 7px 4px 0; opacity:.3; background-image:linear-gradient(#8a80af20 1px,transparent 1px),linear-gradient(90deg,#8a80af20 1px,transparent 1px); background-size:24px 24px; mask-image:linear-gradient(90deg,transparent,#000 32%,#000 85%,transparent); }
.art-orbit { position:absolute; width:205px; height:110px; top:54px; left:82px; border:1px solid #9789cf55; border-radius:50%; transform:rotate(-30deg); }
.art-orbit.orbit-two { width:181px; height:123px; top:47px; left:92px; transform:rotate(53deg); border-color:#a699e147; }
.art-axis { position:absolute; z-index:2; background:#c6baff55; }
.art-axis.axis-x { width:215px; height:1px; left:67px; top:117px; transform:rotate(-19deg); }
.art-axis.axis-y { width:1px; height:183px; left:179px; top:22px; transform:rotate(34deg); }
.art-line { position:absolute; z-index:3; height:2px; border-radius:3px; background:linear-gradient(90deg,#9885ed00,#a89bf0,#d7cfff); transform-origin:left; box-shadow:0 0 11px #b2a6ed55; }
.art-line.line-one { width:118px; left:139px; top:119px; transform:rotate(-42deg); }
.art-line.line-two { width:94px; left:139px; top:119px; transform:rotate(20deg); background:linear-gradient(90deg,#9d91dd,#6d81b8); opacity:.8; }
.art-point { position:absolute; z-index:4; width:6px; height:6px; border:1px solid #e3dcff; border-radius:50%; background:#a798f3; box-shadow:0 0 9px #ad9bff; }
.art-point.point-one { left:136px; top:116px; }
.art-point.point-two { left:219px; top:58px; }
.art-point.point-three { left:226px; top:151px; }
.art-label { position:absolute; z-index:5; color:#d3caff; font:14px Georgia, serif; }
.art-label.label-a { left:225px; top:45px; }
.art-label.label-b { left:232px; top:153px; }
.art-equation { position:absolute; top:49px; left:32px; color:#aaa0d0; opacity:.8; font:italic 14px Georgia, serif; }
.art-equation span { color:#8a83a2; }
.hero-week-tag { position:absolute; right:20px; bottom:14px; z-index:3; color:#85818f; font-size:12px; letter-spacing:.85px; }
.hero-week-tag span { color:#aa9aee; padding:0 4px; }

/* Section headings and panels */
.section-title {
  display:flex; align-items:flex-end; justify-content:space-between;
  margin:24px 0 12px 0; color:var(--text);
  font:600 16px "Manrope", sans-serif; letter-spacing:-.25px;
}
.section-title:after { display:none; }
.card, .card-soft {
  padding:15px; border:1px solid var(--border); border-radius:8px; background:var(--surface);
}
.card-soft { background:var(--surface-raised); }
.card-title { color:var(--text); font:600 13px "Manrope", sans-serif; margin-bottom:12px; }
.muted { color:var(--muted); }
.small { color:var(--text-secondary); font-size:13px; line-height:1.6; }
.tiny { color:var(--muted); font-size:12px; line-height:1.55; }
.mono { font-family:"SFMono-Regular", Consolas, "Liberation Mono", monospace; font-size:12px; }
.nowrap { white-space:nowrap; }

/* Stat cards */
.metrics { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:13px; margin:0 0 4px 0; }
.metric {
  min-height:160px; position:relative; padding:14px 15px 12px;
  border:1px solid var(--border); border-radius:8px; background:var(--surface);
  transition:border-color .15s, background .15s;
}
.metric:hover { border-color:#404147; background:var(--surface-hover); }
.metric .stat-top { display:flex; align-items:center; gap:8px; }
.stat-icon { width:26px; height:26px; flex:0 0 26px; border-radius:6px; display:grid; place-items:center; font-size:13px; font-weight:700; }
.stat-icon.accent { color:#b6a7f8; background:#302a45; }
.stat-icon.ok { color:#9ed0ad; background:#243229; }
.stat-icon.warn { color:#e5b977; background:#352d21; }
.stat-icon.bad { color:#f0a5ae; background:#38262b; }
.stat-icon.info { color:#8fb7e4; background:#222e3b; }
.stat-icon.neutral { color:#a0a1a8; background:#292a2e; }
.metric .k { color:#8d8e96; font-size:13px; font-weight:700; letter-spacing:.9px; }
.metric .v { color:#f1f0f3; font:600 28px "Manrope", sans-serif; letter-spacing:-.7px; margin-top:14px; }
.metric .v.ok { color:var(--ok); }
.metric .v.warn { color:var(--warn); }
.metric .v.bad { color:var(--bad); }
.metric .v.accent { color:#b6a7f8; }
.metric .v.info { color:var(--info); }
.metric .sub { color:#9798a1; font-size:13px; margin:4px 0 12px; }

.status-strip { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:8px; margin:0 0 14px 0; }
.status-cell { display:flex; align-items:center; justify-content:space-between; gap:8px; padding:10px 12px; border:1px solid var(--border); border-radius:6px; background:var(--surface); }
.status-cell .k { color:#81828a; font-size:12px; font-weight:700; letter-spacing:.9px; }
.status-cell .v { color:#e5e4e8; font:600 13px "SFMono-Regular", Consolas, monospace; }

/* Badges and callouts */
.badge {
  display:inline-flex; align-items:center; gap:5px; padding:3px 7px;
  border:1px solid transparent; border-radius:4px;
  font-size:12px; font-weight:700; letter-spacing:.35px; white-space:nowrap;
}
.badge-ok { background:var(--ok-soft); color:var(--ok); border-color:rgba(131,201,162,.28); }
.badge-bad { background:var(--bad-soft); color:var(--bad); border-color:rgba(229,139,152,.28); }
.badge-warn { background:var(--warn-soft); color:var(--warn); border-color:rgba(231,180,107,.28); }
.badge-info { background:var(--accent-wash); color:#b6a9f8; border-color:var(--accent-line); }
.badge-neutral { background:#222326; color:#a0a1a8; border-color:var(--border); }

.callout {
  display:flex; gap:10px; align-items:flex-start; padding:14px;
  border:1px solid #393345; border-radius:8px; background:#211f28; margin:12px 0 18px 0;
}
.callout .mark { width:24px; height:24px; flex:0 0 24px; border-radius:6px; display:grid; place-items:center; background:#342d43; color:#c2b4fa; font-size:12px; font-weight:700; }
.callout.ok .mark { background:#243229; color:#9ed0ad; }
.callout.warn .mark { background:#352d21; color:#e5b977; }
.callout.bad .mark { background:#38262b; color:#f0a5ae; }
.callout b { color:var(--text); font:600 13px "Manrope", sans-serif; }
.callout p { margin:5px 0 0; color:#aaa8b2; font-size:13px; line-height:1.7; }

/* Flow and architecture */
.flow { display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:8px; margin-top:12px; }
.flow.vertical, .arch.vertical { grid-template-columns:1fr; }
.flow-step {
  position:relative; padding:12px; min-height:86px;
  background:var(--surface); border:1px solid var(--border); border-radius:8px;
  transition:border-color .15s, background .15s;
}
.flow-step:hover { border-color:var(--accent-line); background:var(--surface-hover); }
.flow-step:not(:last-child):after { content:"→"; position:absolute; right:-11px; top:50%; transform:translateY(-50%); color:#625d70; font-size:12px; z-index:2; }
.flow.vertical .flow-step:not(:last-child):after { content:"↓"; right:50%; bottom:-13px; top:auto; transform:translateX(50%); }
.flow-step .n { color:#b6a9f8; font-size:12px; font-weight:800; letter-spacing:1px; }
.flow-step .t { color:var(--text); font:600 13px "Manrope", sans-serif; margin-top:5px; }
.flow-step .d { color:var(--muted); font-size:12px; line-height:1.55; margin-top:4px; }
.arch { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:8px; }
.arch-node { padding:12px; min-height:74px; background:var(--surface); border:1px solid var(--border); border-radius:8px; }
.arch-node .t { color:var(--text); font:600 13px "Manrope", sans-serif; }
.arch-node .d { color:var(--muted); font-size:12px; line-height:1.5; margin-top:4px; }
.arch-node.accent { border-color:#4b4268; background:#211f28; }

/* Comparisons */
.compare { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
.compare-head {
  display:flex; align-items:center; justify-content:space-between; gap:8px;
  padding:11px 14px; border:1px solid var(--border); border-bottom:none;
  border-radius:8px 8px 0 0; font:600 13px "Manrope", sans-serif;
}
.compare-head.old { color:#f0a5ae; background:rgba(229,139,152,.07); }
.compare-head.new { color:var(--ok); background:rgba(131,201,162,.07); }
.compare-body { padding:14px; border:1px solid var(--border); border-radius:0 0 8px 8px; background:var(--surface); }
.kv { display:grid; grid-template-columns:minmax(130px,.42fr) 1fr; gap:6px 12px; align-items:start; font-size:13px; }
.kv .k { color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.7px; font-weight:700; padding-top:1px; }
.kv .v { color:#dedee4; line-height:1.6; word-break:break-word; }
.kv .v.changed { color:var(--warn); }
.list-tight { margin:5px 0 0 0; padding-left:18px; color:var(--text-secondary); font-size:13px; line-height:1.75; }
.list-tight li { margin:0; }

/* Verdict, outcomes and progress */
.verdict { position:relative; padding:16px; border-radius:8px; background:var(--surface); border:1px solid var(--border); }
.verdict.ok { background:linear-gradient(90deg, rgba(131,201,162,.04), transparent 40%); }
.verdict.bad { background:linear-gradient(90deg, rgba(229,139,152,.04), transparent 40%); }
.verdict-top { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.verdict-decision { font:700 24px "Manrope", sans-serif; letter-spacing:-.6px; line-height:1; }
.verdict.ok .verdict-decision { color:var(--ok); }
.verdict.bad .verdict-decision { color:var(--bad); }
.verdict-reason { color:var(--muted); font-family:"SFMono-Regular", Consolas, monospace; font-size:13px; margin-top:8px; }
.verdict-meta { display:flex; gap:7px; flex-wrap:wrap; margin-top:12px; align-items:center; }
.outcome-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; margin:14px 0; }
.outcome { padding:14px; background:var(--surface); border:1px solid var(--border); border-radius:8px; }
.outcome .side { color:var(--muted); font-size:12px; font-weight:700; letter-spacing:.9px; text-transform:uppercase; }
.outcome .value { font:600 24px "Manrope", sans-serif; letter-spacing:-.6px; margin-top:7px; }
.outcome.bad .value { color:var(--bad); }
.outcome.ok .value { color:var(--ok); }
.outcome .detail { color:var(--muted); font-size:12px; margin-top:5px; line-height:1.55; }
.progress { height:4px; border-radius:4px; background:#303136; overflow:hidden; margin-top:10px; }
.progress > i { display:block; height:100%; border-radius:4px; background:linear-gradient(90deg,#907ce0,#b1a3f7); }
.legend { display:flex; gap:12px; flex-wrap:wrap; font-size:12px; color:var(--muted); align-items:center; }
.legend span { display:inline-flex; align-items:center; gap:5px; }
.legend i { width:6px; height:6px; border-radius:50%; display:inline-block; }

/* Timeline */
.timeline { position:relative; padding-left:18px; margin-top:6px; }
.timeline:before { content:""; position:absolute; left:4px; top:6px; bottom:6px; width:1px; background:var(--border); }
.tl-item { position:relative; padding:0 0 14px 0; }
.tl-item:before { content:""; position:absolute; left:-16px; top:5px; width:7px; height:7px; border-radius:50%; background:#625d70; border:1px solid var(--bg); }
.tl-item.allow:before { background:var(--ok); }
.tl-item.deny:before { background:var(--bad); }
.tl-item.change:before { background:var(--warn); }
.tl-item.check:before { background:#b6a9f8; }
.tl-item.diverge:before { background:#e3dcff; }
.tl-top { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.tl-kind { color:var(--muted); font-size:12px; font-weight:700; letter-spacing:.5px; }
.tl-label { color:#dedee4; font-size:13px; font-weight:600; }
.tl-detail { color:var(--text-secondary); font-size:12px; margin-top:4px; line-height:1.6; word-break:break-word; }
.tl-time { color:var(--muted); font-size:12px; font-family:"SFMono-Regular", Consolas, monospace; margin-top:3px; }
.cmp-step { position:relative; padding:0 0 14px 18px; }
.cmp-step:before { content:""; position:absolute; left:2px; top:5px; width:7px; height:7px; border-radius:50%; background:#625d70; border:1px solid var(--surface); }
.cmp-step.diverge:before { background:#e3dcff; }
.cmp-step:after { content:""; position:absolute; left:5px; top:14px; bottom:-2px; width:1px; background:var(--border); }
.cmp-step:last-child:after { display:none; }
.cmp-head { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.cmp-num { color:var(--muted); font-size:12px; font-weight:800; }
.cmp-label { color:#dedee4; font-size:13px; font-weight:600; }
.cmp-detail { color:var(--text-secondary); font-size:12px; line-height:1.6; margin-top:4px; word-break:break-word; }

/* Tables */
.table-wrap { width:100%; overflow-x:auto; -webkit-overflow-scrolling:touch; border:1px solid var(--border); border-radius:8px; background:var(--surface); }
.tbl { width:100%; border-collapse:collapse; font-size:12px; min-width:660px; }
.tbl th { text-align:left; color:var(--muted); font-size:12px; letter-spacing:.7px; text-transform:uppercase; font-weight:700; padding:10px 12px; border-bottom:1px solid var(--border); white-space:nowrap; }
.tbl td { padding:11px 12px; border-bottom:1px solid var(--border-soft); color:#dedee4; line-height:1.55; vertical-align:top; word-break:break-word; }
.tbl tr:hover td { background:var(--surface-hover); }
.tbl tr:last-child td { border-bottom:none; }

/* Numbered setup steps */
.step-list { display:grid; gap:8px; margin:14px 0 4px 0; }
.step-row { display:grid; grid-template-columns:26px 1fr; gap:12px; align-items:start; padding:12px 14px; border:1px solid var(--border); border-radius:8px; background:var(--surface); }
.step-row .num { width:26px; height:26px; display:grid; place-items:center; border-radius:6px; background:#302a45; color:#b6a7f8; font:700 12px "Manrope", sans-serif; }
.step-row .body { min-width:0; }
.step-row .body b { color:var(--text); font:600 13px "Manrope", sans-serif; }
.step-row .body p { margin:4px 0 0; color:var(--text-secondary); font-size:13px; line-height:1.65; }

/* Empty state */
.empty { min-height:142px; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:20px; border:1px dashed #393a40; border-radius:8px; color:var(--muted); background:var(--surface); text-align:center; }
.empty b { color:var(--text); display:block; margin-bottom:6px; font-size:13px; }

/* Presets, drift matrix, activity and rings */
.preset-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }
.preset-grid .tiny { padding:9px 10px; border:1px solid var(--border-soft); border-radius:6px; background:var(--surface); }
.drift { display:grid; grid-template-columns:minmax(110px,1fr) minmax(90px,.75fr) minmax(90px,.75fr) minmax(180px,1.5fr); gap:7px; align-items:stretch; }
.drift .h { color:var(--muted); font-size:12px; font-weight:700; letter-spacing:.7px; text-transform:uppercase; padding:0 8px 3px 8px; }
.drift .cell { display:flex; align-items:center; gap:6px; min-height:40px; padding:9px 11px; border:1px solid var(--border); border-radius:6px; background:var(--surface); font-size:13px; color:#dedee4; word-break:break-word; }
.drift .cell.ok { color:var(--ok); background:rgba(131,201,162,.06); border-color:rgba(131,201,162,.22); }
.drift .cell.bad { color:var(--bad); background:rgba(229,139,152,.06); border-color:rgba(229,139,152,.22); }
.drift .cell.changed { box-shadow:0 0 0 1px var(--warn), 0 0 14px rgba(231,180,107,.07); }
.drift .cell .arrow { color:var(--warn); font-weight:800; }
.drift .cell .reason { font-family:"SFMono-Regular", Consolas, monospace; font-size:12px; color:var(--muted); }
.activity { display:grid; gap:0; overflow:hidden; border:1px solid var(--border); border-radius:8px; background:var(--surface); }
.activity-item { display:grid; grid-template-columns:auto 1fr auto; gap:11px; align-items:center; padding:11px 13px; background:transparent; }
.activity-item + .activity-item { border-top:1px solid var(--border-soft); }
.activity-item:hover { background:var(--surface-hover); }
.activity-dot { width:6px; height:6px; border-radius:50%; background:#b6a9f8; box-shadow:0 0 0 3px var(--accent-wash); }
.activity-dot.allow { background:var(--ok); box-shadow:0 0 0 3px var(--ok-soft); }
.activity-dot.deny { background:var(--bad); box-shadow:0 0 0 3px var(--bad-soft); }
.activity-dot.change { background:var(--warn); box-shadow:0 0 0 3px var(--warn-soft); }
.activity-dot.diverge { background:#e3dcff; box-shadow:0 0 0 3px rgba(227,220,255,.12); }
.activity-label { color:#dedee4; font-size:13px; font-weight:600; }
.activity-detail { color:var(--muted); font-size:12px; margin-top:3px; line-height:1.5; }
.activity-time { color:var(--muted); font-size:12px; font-family:"SFMono-Regular", Consolas, monospace; white-space:nowrap; }
.ring-wrap { display:flex; align-items:center; gap:14px; flex-wrap:wrap; }
.ring { position:relative; width:50px; height:50px; flex:0 0 50px; border-radius:50%; background:conic-gradient(#a092ee calc(var(--pct) * 1%), #343238 0); display:grid; place-items:center; }
.ring:after { content:""; position:absolute; inset:5px; border-radius:50%; background:var(--surface); }
.ring .ring-value { position:relative; z-index:1; font:600 13px "Manrope", sans-serif; color:#e7e4f2; }
.ring-copy b { display:block; color:var(--text); font:600 13px "Manrope", sans-serif; }
.ring-copy span { display:block; color:var(--muted); font-size:12px; line-height:1.6; margin-top:5px; max-width:430px; }

@keyframes fadeIn { from { opacity:0; } to { opacity:1; } }
.hero, .metric, .verdict, .outcome, .tl-item, .cmp-step { animation:fadeIn .18s ease both; }
.metric:nth-child(2) { animation-delay:.03s; }
.metric:nth-child(3) { animation-delay:.06s; }
.metric:nth-child(4) { animation-delay:.09s; }
.metric:nth-child(5) { animation-delay:.12s; }

/* Streamlit controls */
.stButton > button, .stDownloadButton > button {
  min-height:33px; padding:0 11px; border:1px solid #303136; border-radius:6px;
  background:var(--surface); color:#c4c4ca; font-size:13px; font-weight:600;
  transition:background .15s, border-color .15s, transform .15s;
}
.stButton > button:hover, .stDownloadButton > button:hover { background:var(--surface-hover); border-color:#42434a; color:var(--text); transform:translateY(-1px); }
.stButton > button[kind="primary"] { background:#a496ef; border-color:#a79aee; color:#181522; font-weight:700; }
.stButton > button[kind="primary"]:hover { background:#b4a8ff; border-color:#b4a8ff; color:#181522; }
button:focus-visible, input:focus-visible, [role="tab"]:focus-visible { outline:2px solid #a99af5; outline-offset:3px; }
div[data-baseweb="select"] > div, div[data-baseweb="base-input"] > div { background:var(--surface)!important; border-color:var(--border)!important; border-radius:6px!important; }
div[data-baseweb="select"] *,
div[data-baseweb="select"] [value],
div[data-baseweb="select"] input::placeholder,
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stDateInput input,
.stTimeInput input,
.stMultiSelect input,
.stMultiSelect [role="button"] {
  color:var(--text)!important;
  -webkit-text-fill-color:var(--text)!important;
}
input::placeholder, textarea::placeholder { color:var(--muted)!important; opacity:1!important; -webkit-text-fill-color:var(--muted)!important; }
div[data-baseweb="select"] input::placeholder,
div[data-baseweb="base-input"] input::placeholder { color:var(--muted)!important; -webkit-text-fill-color:var(--muted)!important; }
[role="option"] { color:var(--text)!important; background:var(--surface)!important; }
[role="option"][aria-selected="true"] { color:#e6e0ff!important; background:#252238!important; }
.stSelectbox label, .stRadio label, .stCheckbox label, .stTextInput label, .stMultiselect label { color:#a0a1a8!important; font-size:13px!important; }
.stTabs [data-baseweb="tab-list"] { gap:4px; border-bottom:1px solid var(--border-soft); }
.stTabs [data-baseweb="tab"] { color:var(--muted); font-size:13px; font-weight:600; border-radius:6px 6px 0 0; padding:9px 13px; }
.stTabs [aria-selected="true"] { color:#e6e0ff!important; background:#252238!important; }
.stAlert { border-radius:8px; font-size:13px; color:var(--text)!important; }
.stToast { background:var(--surface-raised)!important; color:var(--text)!important; }
.stExpander, .stExpander details, .stExpander summary { background:var(--surface)!important; color:var(--text)!important; }
.stExpander { border:1px solid var(--border)!important; border-radius:8px!important; }
.stExpander summary { font-weight:600; }
.stExpander summary:hover { background:var(--surface-hover)!important; }
.stExpander [data-testid="stExpanderToggleIcon"] { color:var(--text)!important; }
.stJson { color:var(--text)!important; }
hr { border-color:var(--border-soft)!important; }
code { color:#d0c5ff; background:#1d1d21; padding:1px 5px; border-radius:4px; }
.stCaption { color:var(--muted)!important; font-size:13px!important; }

@media (max-width:1100px) {
  section[data-testid="stSidebar"] { width:218px!important; flex-basis:218px!important; }
  .block-container { padding-left:28px; padding-right:28px; }
  .hero-art { right:1px; opacity:.62; }
}
@media (max-width:1240px) {
  .metrics { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .flow { grid-template-columns:repeat(3,minmax(0,1fr)); }
  .flow-step:not(:last-child):after { display:none; }
  .status-strip { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .arch { grid-template-columns:repeat(3,minmax(0,1fr)); }
  .drift { grid-template-columns:1fr 1fr; }
  .drift .h { display:none; }
}
@media (max-width:860px) {
  .block-container { padding-left:16px; padding-right:16px; }
  .metrics { grid-template-columns:1fr 1fr; }
  .compare, .outcome-grid { grid-template-columns:1fr; }
  .arch { grid-template-columns:1fr 1fr; }
  .hero { padding:20px 18px; }
  .hero h2 { font-size:22px; }
  .hero-content { width:100%; }
  .hero-art { width:220px; right:-82px; opacity:.2; }
  .drift { grid-template-columns:1fr; }
  .activity-item { grid-template-columns:auto 1fr; }
  .activity-time { grid-column:2; }
  .topbar { align-items:flex-start; }
  .topbar-right { justify-content:flex-start; }
}
@media (prefers-reduced-motion: reduce) {
  *, *:before, *:after { animation-duration:.01ms!important; transition-duration:.01ms!important; }
}
</style>
"""


def esc(value) -> str:
    return html.escape("" if value is None else str(value))


def tone_from_decision(decision: str) -> str:
    return {"ALLOW": "ok", "DENY": "bad"}.get(str(decision).upper(), "neutral")


def badge(text: str, tone: str = "neutral", title: str = "") -> str:
    tip = f' title="{esc(title)}"' if title else ""
    return f'<span class="badge badge-{esc(tone)}"{tip}>{esc(text)}</span>'


def metric(label: str, value, tone: str = "", sub: str = "") -> str:
    icons = {
        "accent": "◈",
        "ok": "✓",
        "warn": "!",
        "bad": "×",
        "info": "i",
        "neutral": "·",
    }
    tone = tone or "neutral"
    sub_html = f'<div class="sub">{esc(sub)}</div>' if sub else ""
    return (
        f'<div class="metric"><div class="stat-top">'
        f'<span class="stat-icon {esc(tone)}">{icons.get(tone, "·")}</span>'
        f'<span class="k">{esc(label)}</span></div>'
        f'<div class="v {esc(tone)}">{esc(value)}</div>{sub_html}</div>'
    )


def metrics(items) -> str:
    return '<div class="metrics">' + "".join(metric(*item) for item in items) + "</div>"


def hero(kicker: str, title: str, body: str, meta=()) -> str:
    chips = "".join(
        f'<span class="badge badge-{esc(tone)}">{esc(text)}</span>' for text, tone in meta
    )
    meta_html = f'<div class="hero-meta">{chips}</div>' if meta else ""
    art = (
        '<div class="hero-art" aria-hidden="true">'
        '<div class="art-grid"></div>'
        '<div class="art-orbit"></div><div class="art-orbit orbit-two"></div>'
        '<div class="art-axis axis-x"></div><div class="art-axis axis-y"></div>'
        '<div class="art-line line-one"></div><div class="art-line line-two"></div>'
        '<div class="art-point point-one"></div><div class="art-point point-two"></div>'
        '<div class="art-point point-three"></div>'
        '<span class="art-label label-a">v₁</span><span class="art-label label-b">v₂</span>'
        '<div class="art-equation">A<span>(</span>t<span>)</span> = policy</div>'
        '</div>'
        '<div class="hero-week-tag">LOCAL ENGINE <span>•</span> OBSERVABILITY LAB</div>'
    )
    return (
        f'<div class="hero"><div class="hero-content">'
        f'<div class="hero-kicker"><span class="hero-kicker-dot"></span>{esc(kicker)}</div>'
        f'<h2>{esc(title)}</h2><p>{esc(body)}</p>{meta_html}</div>{art}</div>'
    )


def section(title: str) -> str:
    return f'<div class="section-title"><span>{esc(title)}</span></div>'


def kv(rows, changed_keys=()) -> str:
    parts = []
    for key, value in rows:
        cls = "v changed" if key in changed_keys else "v"
        parts.append(f'<div class="k">{esc(key)}</div><div class="{cls}">{esc(value)}</div>')
    return '<div class="kv">' + "".join(parts) + "</div>"


def bullets(items) -> str:
    if not items:
        return '<div class="small muted">None recorded.</div>'
    return '<ul class="list-tight">' + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def card(body: str) -> str:
    return f'<div class="card">{body}</div>'


def empty_state(title: str, body: str) -> str:
    return f'<div class="empty"><b>{esc(title)}</b>{esc(body)}</div>'


def callout(title: str, body: str, tone: str = "info", mark: str = "i") -> str:
    return (
        f'<div class="callout {esc(tone)}"><div class="mark">{esc(mark)}</div><div>'
        f'<b>{esc(title)}</b><p>{esc(body)}</p></div></div>'
    )


def progress(percent: float) -> str:
    pct = max(0, min(100, int(round(percent * 100))))
    return f'<div class="progress" role="progressbar" aria-valuenow="{pct}"><i style="width:{pct}%"></i></div>'


def outcome(side: str, value: str, detail: str, tone: str) -> str:
    return (
        f'<div class="outcome {esc(tone)}"><div class="side">{esc(side)}</div>'
        f'<div class="value">{esc(value)}</div><div class="detail">{esc(detail)}</div></div>'
    )


def outcomes(items) -> str:
    return '<div class="outcome-grid">' + "".join(outcome(*item) for item in items) + "</div>"


def legend(items) -> str:
    parts = []
    for label, color in items:
        parts.append(f'<span><i style="background:{esc(color)}"></i>{esc(label)}</span>')
    return '<div class="legend">' + "".join(parts) + "</div>"


def verdict(decision: str, reason: str, executed: bool, mutations: int) -> str:
    tone = "ok" if str(decision).upper() == "ALLOW" else "bad"
    color = "ok" if tone == "ok" else "bad"
    return (
        f'<div class="verdict {tone}" style="border-left:3px solid var(--{color});">'
        f'<div class="verdict-top"><span class="tiny">Boundary decision</span>'
        f'{badge(decision, tone, title="Returned by AuthorizationBoundary.enforce()")}'
        f'<span class="verdict-decision">{esc(decision)}</span></div>'
        f'<div class="verdict-reason">{esc(reason)}</div>'
        f'<div class="verdict-meta">'
        f'{badge("EXECUTED" if executed else "NOT EXECUTED", "ok" if executed else "neutral")}'
        f'{badge(f"{mutations} mutation(s)", "warn" if mutations else "neutral")}'
        f'<span class="tiny">Decision and state are read from the engine result.</span>'
        f'</div></div>'
    )


def comparison_panel(heading: str, tone: str, steps) -> str:
    parts = [f'<div class="compare-head {esc(tone)}"><span>{esc(heading)}</span></div><div class="compare-body">']
    for number, label, detail, *flag in steps:
        cls = "cmp-step diverge" if flag else "cmp-step"
        mark = badge("DIVERGENCE", "warn") if flag else ""
        parts.append(
            f'<div class="{cls}"><div class="cmp-head"><span class="cmp-num">{esc(number)}</span>'
            f'<span class="cmp-label">{esc(label)}</span>{mark}</div>'
            f'<div class="cmp-detail">{esc(detail)}</div></div>'
        )
    parts.append("</div>")
    return "".join(parts)


def timeline(events, highlight_kinds=()) -> str:
    if not events:
        return empty_state("No events yet", "Run a scenario or simulator request to produce real engine events.")
    tone_map = {
        "decision": "check",
        "authorization.checked": "check",
        "revalidation": "check",
        "permission.revoked": "change",
        "permission.already_revoked": "change",
        "tool.added": "change",
        "tool.claim_ignored": "change",
        "delegation.created": "change",
        "resource.mutated": "allow",
        "resource.unchanged": "neutral",
        "execution": "diverge",
    }
    parts = []
    for event in events:
        decision = str(event.get("decision") or event.get("label") or "").upper()
        tone = tone_map.get(event.get("kind"), "neutral")
        if event.get("kind") == "decision":
            tone = "allow" if decision == "ALLOW" else "deny" if decision == "DENY" else "check"
        if event.get("divergence"):
            tone = "diverge"
        parts.append(
            f'<div class="tl-item {tone}"><div class="tl-top">'
            f'<span class="tl-kind">{esc(event.get("kind"))}</span>'
            f'<span class="tl-label">{esc(event.get("label"))}</span>'
            + (badge("DIVERGENCE", "warn") if event.get("divergence") else "")
            + (badge(event.get("source"), "info") if event.get("source") else "")
            + '</div>'
            + (f'<div class="tl-detail">{esc(event.get("detail"))}</div>' if event.get("detail") else "")
            + (f'<div class="tl-time">{esc(event.get("timestamp"))}</div>' if event.get("timestamp") else "")
            + '</div>'
        )
    return '<div class="timeline">' + "".join(parts) + "</div>"


def drift_matrix(rows) -> str:
    """Visual comparison of original vs current decisions produced by the engine."""
    headers = ["Action", "Original", "Current", "Engine reason"]
    parts = ["<div class=\"drift\">"]
    parts.extend(f'<div class="h">{esc(h)}</div>' for h in headers)
    for row in rows:
        action = str(row.get("action", ""))
        before = str(row.get("original_decision", ""))
        after = str(row.get("current_decision", ""))
        reason = str(row.get("current_reason", ""))
        changed = bool(row.get("relevant"))
        parts.append(f'<div class="cell">{esc(action)}</div>')
        parts.append(f'<div class="cell {tone_from_decision(before)}">{esc(before)}</div>')
        parts.append(
            f'<div class="cell {tone_from_decision(after)}'
            + (' changed"' if changed else '"')
            + f'>{esc(after)}'
            + (' <span class="arrow">↗</span>' if changed else "")
            + "</div>"
        )
        parts.append(f'<div class="cell"><span class="reason">{esc(reason)}</span></div>')
    parts.append("</div>")
    return "".join(parts)


def activity(events) -> str:
    """Compact activity feed from real engine/adapter events."""
    if not events:
        return empty_state("No activity yet", "Actions will appear here after a real scenario or request.")

    tone_map = {
        "permission.revoked": "change",
        "permission.already_revoked": "change",
        "resource.mutated": "allow",
        "execution": "diverge",
        "revalidation": "check",
    }
    parts = ['<div class="activity">']
    for event in events:
        decision = str(event.get("decision") or event.get("label") or "").upper()
        tone = tone_map.get(event.get("kind"), "check")
        if event.get("kind") == "decision":
            tone = "allow" if decision == "ALLOW" else "deny" if decision == "DENY" else "check"
        if event.get("divergence"):
            tone = "diverge"
        source = event.get("source") or event.get("scenario") or ""
        label = str(event.get("label") or event.get("kind") or "event")
        detail = str(event.get("detail") or "")
        if source:
            detail = f"{source} · {detail}" if detail else str(source)
        stamp = str(event.get("timestamp") or "")[:19].replace("T", " ")
        parts.append(
            f'<div class="activity-item"><span class="activity-dot {esc(tone)}"></span><div>'
            f'<div class="activity-label">{esc(label)}</div>'
            + (f'<div class="activity-detail">{esc(detail)}</div>' if detail else "")
            + '</div>'
            + (f'<div class="activity-time">{esc(stamp)}</div>' if stamp else "")
            + '</div>'
        )
    parts.append("</div>")
    return "".join(parts)


def ring(percent: float, value: str, title: str, copy: str) -> str:
    pct = max(0, min(100, int(round(percent * 100))))
    return (
        f'<div class="ring-wrap"><div class="ring" style="--pct:{pct}" '
        f'role="img" aria-label="{esc(title)}: {pct}%"><span class="ring-value">{esc(value)}</span></div>'
        f'<div class="ring-copy"><b>{esc(title)}</b><span>{esc(copy)}</span></div></div>'
    )
