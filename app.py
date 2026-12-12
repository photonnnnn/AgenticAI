import base64
import html
import os
from pathlib import Path

import streamlit as st

import agents

st.set_page_config(page_title="Wanderly India · Plan your escape", page_icon="🟡", layout="wide",
                   initial_sidebar_state="collapsed")

# ───────────────────────── CONTENT / IMAGES (edit freely) ─────────────────────────
# Drop your own photos into ./assets and name them as below (jpg/png/webp) and they
# are used automatically. Otherwise the remote URL is used; if that fails too, a
# colour gradient shows so the layout never breaks.
def U(photo_id: str, w: int = 1600) -> str:
    return f"https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w={w}&q=80"

IMAGES = {
    "hero":     U("photo-1507525428034-b723cf961d3e"),
    "intro":    U("photo-1524492412937-b28074a5d7da", 1200),
    "goa":      U("photo-1512343879784-a960bf40e7f2", 900),
    "kerala":   U("photo-1602216056096-3b40cc0c9944", 900),
    "ladakh":   U("photo-1506905925346-21bda4d32df4", 900),
    "rajasthan": U("photo-1477587458883-47145ed94245", 900),
    "andaman":  U("photo-1559128010-7c1ad6e1b6a5", 900),
    "culture":  U("photo-1561361513-2d000a50f0dc", 900),
}
GRADIENTS = {
    "hero": "linear-gradient(135deg,#c2692b,#1d7a74)", "intro": "linear-gradient(135deg,#6b8f3a,#2f6b2f)",
    "goa": "linear-gradient(160deg,#4fc3f7,#f9e12b)", "kerala": "linear-gradient(160deg,#2e7d32,#a5d6a7)",
    "ladakh": "linear-gradient(160deg,#90a4ae,#37474f)", "rajasthan": "linear-gradient(160deg,#ef6c00,#ad1457)",
    "andaman": "linear-gradient(160deg,#00acc1,#004d60)", "culture": "linear-gradient(160deg,#8e24aa,#ff7043)",
}

def img(key: str) -> str:
    """CSS background-image value: local asset > remote URL, gradient underneath."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = Path(__file__).parent / "assets" / f"{key}.{ext}"
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode()
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            return f"url('data:image/{mime};base64,{b64}'), {GRADIENTS[key]}"
    return f"url('{IMAGES[key]}'), {GRADIENTS[key]}"

DESTINATIONS = [
    ("goa", "Goa", "Susegad shores, Portuguese lanes and sunsets that run late."),
    ("kerala", "Kerala", "Backwaters, spice hills and houseboats that drift at their own pace."),
    ("ladakh", "Ladakh", "High passes, turquoise lakes and monasteries above the clouds."),
    ("rajasthan", "Rajasthan", "Forts, deserts and bazaars painted in every shade of sunset."),
    ("andaman", "Andaman", "Clear water, coral reefs and beaches where time slows down."),
]

# ───────────────────────── STYLES ─────────────────────────
YELLOW, GREEN, SLATE, TEAL, CREAM = "#F9E12B", "#3E9A1A", "#4A5F7A", "#3F5558", "#FFF7E0"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp {{ font-family:'Outfit',sans-serif !important; }}
header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"] {{ display:none !important; }}
.stApp {{ background:{SLATE}; scroll-behavior:smooth; }}
.block-container {{ padding:0 !important; max-width:100% !important; }}
[data-testid="stVerticalBlock"] {{ gap:0 !important; }}
.full {{ width:100%; position:relative; }}

/* NAV */
.nav {{ position:fixed; top:0; left:0; right:0; z-index:999; display:flex; align-items:center;
  justify-content:space-between; padding:14px 28px; color:#fff; font-size:11px; letter-spacing:.06em;
  background:linear-gradient(#0006,#0000); }}
.nav a {{ color:#fff !important; text-decoration:none !important; text-transform:uppercase; font-weight:600; }}
.nav .brand {{ font-size:16px; text-transform:none; letter-spacing:0; font-weight:700; }}
.nav .brand small {{ font-weight:400; opacity:.8; margin-left:10px; font-size:10px; }}
.nav .links {{ display:flex; gap:22px; }}
.nav .cta {{ display:flex; align-items:center; gap:10px; }}
.dot {{ width:38px; height:38px; border-radius:50%; background:{YELLOW}; color:#111; display:grid;
  place-items:center; font-size:16px; transition:transform .25s; }}
.nav .cta:hover .dot {{ transform:scale(1.15) rotate(-20deg); }}
@media(max-width:900px){{ .nav .links{{display:none;}} }}

/* HERO */
.hero {{ height:100vh; min-height:620px; display:flex; flex-direction:column; align-items:center;
  justify-content:center; text-align:center; background-size:cover; background-position:center; }}
.hero::before {{ content:""; position:absolute; inset:0; background:linear-gradient(#0003,#0006); }}
.hero > * {{ position:relative; }}
.hero h1 {{ color:{YELLOW}; font-weight:700; font-size:clamp(46px,9vw,140px); line-height:.98;
  letter-spacing:-.025em; margin:0 6vw; }}
.hero p {{ color:#fff; font-weight:600; font-size:clamp(18px,2.2vw,32px); margin-top:28px; }}
.badge {{ position:absolute !important; right:18vw; top:52%; width:96px; height:96px; border-radius:50%;
  background:#fff; color:#111; display:grid; place-items:center; font-size:10px; font-weight:700;
  letter-spacing:.12em; text-align:center; text-decoration:none !important; animation:spin 14s linear infinite; }}
.badge:hover {{ animation-play-state:paused; }}
@keyframes spin {{ to {{ transform:rotate(360deg); }} }}
.scroll-hint {{ position:absolute !important; bottom:22px; left:50%; transform:translateX(-50%);
  color:#fff; font-size:11px; letter-spacing:.2em; text-transform:uppercase; opacity:.85; }}

/* GREEN INTRO */
.intro {{ background:{GREEN}; padding:12vh 6vw; text-align:center; }}
.intro h2 {{ color:{YELLOW}; font-weight:700; font-size:clamp(44px,10vw,150px); line-height:.95; margin:0; letter-spacing:-.03em; }}
.intro .inset {{ width:min(46vw,640px); aspect-ratio:16/9; margin:-2vw auto; background-size:cover;
  background-position:center; position:relative; z-index:1; border-radius:4px; }}
.intro p {{ color:#fff; font-weight:500; max-width:760px; margin:6vh auto 0; font-size:17px; line-height:1.6; }}

/* DESTINATION PANELS */
.rail {{ display:flex; height:88vh; min-height:520px; overflow-x:auto; scroll-snap-type:x mandatory; background:#111; }}
.rail::-webkit-scrollbar {{ height:6px; }} .rail::-webkit-scrollbar-thumb {{ background:{YELLOW}; }}
.panel {{ flex:0 0 28vw; min-width:260px; scroll-snap-align:start; position:relative; background-size:cover;
  background-position:center; transition:flex-basis .55s cubic-bezier(.2,.7,.2,1); display:flex;
  flex-direction:column; justify-content:flex-end; padding:28px; overflow:hidden; }}
.panel::after {{ content:""; position:absolute; inset:0; background:linear-gradient(transparent 45%,#000a); }}
.panel:hover {{ flex-basis:46vw; }}
.panel > * {{ position:relative; z-index:1; }}
.panel h3 {{ color:#fff; font-size:clamp(34px,4.4vw,64px); font-weight:700; margin:0; letter-spacing:-.02em; }}
.panel p {{ color:#fff; max-height:0; opacity:0; overflow:hidden; transition:all .5s; margin:0; font-size:15px; line-height:1.5; }}
.panel:hover p {{ max-height:120px; opacity:1; margin-top:10px; }}
.panel .more {{ margin-top:14px; align-self:flex-start; background:{YELLOW}; color:#111 !important; font-size:10px;
  font-weight:700; letter-spacing:.1em; padding:8px 18px; border-radius:99px; text-decoration:none !important; }}

/* PLANNER (st.container(key="planner")) */
.st-key-planner {{ background:{SLATE}; padding:12vh 6vw 8vh; }}
.planner-head h2 {{ color:{CREAM}; font-size:clamp(44px,8vw,120px); font-weight:700; line-height:.95; letter-spacing:-.03em; margin:0 0 16px; }}
.planner-head h2 em {{ color:{YELLOW}; font-style:normal; }}
.planner-head p {{ color:{CREAM}; opacity:.85; max-width:620px; font-size:17px; line-height:1.6; margin-bottom:34px; }}
.st-key-planner label, .st-key-planner p, .st-key-planner [data-testid="stMarkdownContainer"] {{ color:{CREAM}; }}
.st-key-planner textarea, .st-key-planner input {{ background:#ffffff14 !important; color:{CREAM} !important; border-radius:14px !important; }}
.st-key-planner [data-baseweb="select"] > div, .st-key-planner [data-baseweb="input"], .st-key-planner [data-baseweb="textarea"] {{
  background:#ffffff14 !important; border-radius:14px !important; border:1px solid #ffffff33 !important; }}
.st-key-planner button[kind="primaryFormSubmit"], .st-key-planner button[kind="primary"] {{
  background:{YELLOW} !important; color:#111 !important; font-weight:700; border:0; border-radius:99px; padding:.7rem 2.2rem; }}
.st-key-planner button[kind="primaryFormSubmit"]:hover {{ transform:scale(1.04); }}

/* RESULTS */
.res-title {{ color:{YELLOW}; font-size:clamp(30px,4vw,56px); font-weight:700; margin:60px 0 6px; letter-spacing:-.02em; }}
.res-sub {{ color:{CREAM}; opacity:.85; margin-bottom:26px; }}
.days {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(310px,1fr)); gap:18px; }}
.day {{ background:#ffffff12; border:1px solid #ffffff22; border-radius:22px; padding:24px; color:{CREAM}; }}
.day .n {{ color:{YELLOW}; font-weight:700; font-size:13px; letter-spacing:.14em; text-transform:uppercase; }}
.day h4 {{ margin:6px 0 14px; font-size:24px; color:#fff; font-weight:700; }}
.day .row {{ display:flex; justify-content:space-between; gap:12px; font-size:14px; padding:7px 0; border-top:1px solid #ffffff1a; }}
.day .row b {{ color:{YELLOW}; white-space:nowrap; }}
.day ul {{ margin:10px 0 0 18px; padding:0; font-size:14px; line-height:1.55; }}
.total {{ margin-top:24px; display:flex; flex-wrap:wrap; gap:14px; align-items:center; }}
.chip {{ background:{YELLOW}; color:#111; font-weight:700; padding:12px 24px; border-radius:99px; font-size:18px; }}
.chip.bad {{ background:#ff8a80; }}

/* HERITAGE + FOOTER */
.heritage {{ background:{TEAL}; padding:14vh 6vw; display:grid; grid-template-columns:1fr 1fr; gap:6vw; align-items:center; }}
.heritage h2 {{ color:#B7D6C7; font-size:clamp(48px,9vw,130px); font-weight:700; line-height:.95; margin:0; letter-spacing:-.03em; }}
.heritage .pic {{ aspect-ratio:4/5; background-size:cover; background-position:center; border-radius:6px; }}
.heritage p {{ color:#DDEFE6; font-size:17px; line-height:1.65; margin-top:26px; max-width:520px; }}
@media(max-width:900px){{ .heritage{{grid-template-columns:1fr;}} .badge{{display:none;}} }}
.foot {{ background:#111; color:#fff9; padding:40px 6vw; font-size:13px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:10px; }}
.foot b {{ color:{YELLOW}; }}
</style>
""", unsafe_allow_html=True)

# ───────────────────────── PAGE SECTIONS ─────────────────────────
nav_links = "".join(f'<a href="#dest" target="_self">{n}</a>' for _, n, _ in DESTINATIONS)
st.markdown(f"""
<div class="nav">
  <a class="brand" href="#top" target="_self">Wanderly India<small>Powered by Gemini</small></a>
  <div class="links">{nav_links}</div>
  <a class="cta" href="#planner" target="_self">Start planning <span class="dot">→</span></a>
</div>

<div class="full hero" id="top" style="background-image:{img('hero')}">
  <h1>India:<br>Your Next Escape<br>Awaits You Here</h1>
  <p>Tell us the vibe. Three AI agents plan it, audit it and fix it.</p>
  <a class="badge" href="#planner" target="_self">SEARCH<br>✈<br>TRIP</a>
  <span class="scroll-hint">↓ Scroll to explore</span>
</div>

<div class="full intro">
  <h2>India<br>in 60 Seconds</h2>
  <div class="inset" style="background-image:{img('intro')}"></div>
  <p>A subcontinent of snow passes, tropical coastlines, ancient forts and a thousand cuisines.
  Describe the trip you are dreaming of and get a day-by-day plan with stays, transit, food and
  activities, priced in rupees and checked against your budget.</p>
</div>

<div class="full" id="dest">
  <div class="rail">
    {''.join(f'<div class="panel" style="background-image:{img(k)}"><h3>{n}</h3><p>{d}</p><a class="more" href="#planner" target="_self">PLAN THIS</a></div>' for k, n, d in DESTINATIONS)}
  </div>
</div>
""", unsafe_allow_html=True)

# ───────────────────────── PLANNER ─────────────────────────
def get_api_key():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY")

def money(n): return f"₹{int(n):,}"

with st.container(key="planner"):
    st.markdown('<div id="planner"></div><div class="planner-head"><h2>Where to <em>next?</em></h2>'
                '<p>Write it like you would tell a friend. We will pull out the destination, length, '
                'budget and interests, then let the agents do the rest.</p></div>', unsafe_allow_html=True)

    with st.form("trip"):
        vibe = st.text_area("Your travel vibe", height=110,
                            value="A scenic, relaxed budget beach escape for a weekend starting from Mumbai")
        c1, c2 = st.columns(2)
        cycles = c1.slider("Max review rounds", 1, 4, 3)
        c2.markdown("&nbsp;")
        go = st.form_submit_button("Plan my trip →", type="primary")

    if go:
        key = get_api_key()
        if not key:
            st.error("No GEMINI_API_KEY found. Add it in Streamlit Secrets (or as an environment variable).")
        elif not vibe.strip():
            st.warning("Tell us the vibe first.")
        else:
            try:
                client = agents.make_client(key)
                with st.status("Starting…", expanded=True) as status:
                    status.update(label="Reading your request…")
                    specs = agents.extract_trip_specs(client, vibe)
                    req = agents.TripRequest(**{**specs.model_dump(),
                                                "days": max(1, min(14, specs.days)),
                                                "max_daily_active_hours": max(3.0, min(16.0, specs.max_daily_active_hours))})
                    st.write(f"📍 {req.current_location} → **{req.destination}** · {req.days} days · {money(req.budget_inr)} · {', '.join(req.interests)}")
                    out = agents.run_three_agent_planner(client, req, cycles, on_step=lambda m: (status.update(label=m), st.write(m)))
                    status.update(label="Itinerary verified", state="complete", expanded=False)
                st.session_state["result"] = out
            except Exception as e:
                st.error(f"Planning failed: {e}")

    out = st.session_state.get("result")
    if out:
        p, ok = out["final_plan"], out["within_budget"]
        e = html.escape
        cards = ""
        for d in p["day_plans"]:
            acts = "".join(f"<li>{e(a)}</li>" for a in d["activities"])
            cards += f"""<div class="day"><div class="n">Day {d['day']} · {d['estimated_active_hours']}h</div>
            <h4>{e(d['theme'])}</h4>
            <div class="row"><span>🏨 {e(d['stay_item'])}</span><b>{money(d['stay_cost_inr'])}</b></div>
            <div class="row"><span>🚆 {e(d['transit_item'])}</span><b>{money(d['transit_cost_inr'])}</b></div>
            <div class="row"><span>🍽️ {e(d['food_item'])}</span><b>{money(d['food_cost_inr'])}</b></div>
            <div class="row"><span>🎟️ Activities</span><b>{money(d['activity_cost_inr'])}</b></div><ul>{acts}</ul></div>"""
        st.markdown(f"""
        <div class="res-title">{e(p['current_location'])} → {e(p['destination'])}, {p['days']} days</div>
        <div class="res-sub">{e(p['summary_note'])}</div>
        <div class="days">{cards}</div>
        <div class="total"><span class="chip {'' if ok else 'bad'}">Total {money(out['final_total_cost_inr'])}</span>
        <span style="color:{CREAM}">{'🟢 Within budget' if ok else '🔴 Over budget'} of {money(out['request']['budget_inr'])}
        · {out['cycles_used']} review round(s)</span></div>""", unsafe_allow_html=True)

        with st.expander("See what the reviewer found"):
            for h in out["history"]:
                st.markdown(f"**Round {h['cycle']}** · {money(h['total_cost_inr'])} · {'passed ✅' if h['passed'] else 'needs fixes'}")
                for i in h["issues"]:
                    st.markdown(f"- {i}")

# ───────────────────────── CLOSING ─────────────────────────
st.markdown(f"""
<div class="full heritage">
  <div><h2>Heritage<br>And<br>Culture</h2>
  <p>From Hampi's boulders to Hoysala temples, travel here is as much about people and stories as
  places. Add "history" or "local food" to your vibe and the planner builds days around them.</p></div>
  <div class="pic" style="background-image:{img('culture')}"></div>
</div>
<div class="foot"><span><b>Wanderly India</b> · AI trip planner built with Streamlit + Gemini</span>
<span>Prices are AI estimates. Verify before booking.</span></div>
""", unsafe_allow_html=True)
