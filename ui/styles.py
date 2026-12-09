"""All custom CSS for the violet dark theme and the animations."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

:root {
  --violet: #A78BFA;
  --violet-deep: #7C3AED;
  --violet-glow: rgba(139, 92, 246, .45);
  --pink: #F0ABFC;
  --card: rgba(28, 19, 52, .62);
  --line: rgba(167, 139, 250, .22);
  --muted: #A5A0C0;
  --ok: #86EFAC;
}

html, body, .stApp *:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded) {
  font-family: 'Outfit', system-ui, sans-serif !important;
}
[data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded' !important; }
.stApp code, .stApp pre, .stApp pre * { font-family: ui-monospace, Consolas, monospace !important; }

/* ---------- background with slowly drifting violet glows ---------- */
.stApp {
  background:
    radial-gradient(900px 500px at 10% -10%, rgba(124, 58, 237, .28), transparent 60%),
    radial-gradient(700px 500px at 100% 10%, rgba(217, 70, 239, .16), transparent 60%),
    radial-gradient(800px 600px at 50% 120%, rgba(91, 33, 182, .25), transparent 60%),
    #0D0919;
  background-size: 140% 140%;
  animation: drift 22s ease-in-out infinite alternate;
}
@keyframes drift {
  0%   { background-position: 0% 0%, 100% 0%, 50% 100%, 0 0; }
  100% { background-position: 20% 10%, 80% 15%, 45% 85%, 0 0; }
}

/* ---------- hide Streamlit's default "Running..." widget and deploy button ---------- */
[data-testid="stStatusWidget"], [data-testid="stAppDeployButton"], #MainMenu, footer { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; max-width: 1100px; }

/* ---------- hero ---------- */
.hero { text-align: center; margin: .5rem 0 1.6rem; animation: fadeUp .7s ease both; }
.hero .orb {
  font-size: 3.2rem; display: inline-block;
  filter: drop-shadow(0 0 22px var(--violet-glow));
  animation: float 4s ease-in-out infinite;
}
.hero h1 {
  font-size: 2.9rem !important; font-weight: 800 !important; letter-spacing: -.02em;
  margin: .2rem 0 .3rem !important; padding: 0 !important;
  background: linear-gradient(90deg, #C4B5FD, #F0ABFC, #A78BFA, #C4B5FD);
  background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent !important;
  animation: shimmer 8s linear infinite;
}
.hero p { color: var(--muted); font-size: 1.05rem; margin: 0; }
.chips { display: flex; gap: .45rem; justify-content: center; flex-wrap: wrap; margin-top: .9rem; }
.chip {
  font-size: .78rem; padding: .28rem .7rem; border-radius: 999px;
  background: rgba(167, 139, 250, .1); border: 1px solid var(--line); color: #DDD6FE;
}

/* ---------- glass cards (st.container(border=True)) ---------- */
[data-testid="stVerticalBlockBorderWrapper"], [class*="st-key-card"] {
  background: var(--card) !important;
  border: 1px solid var(--line) !important;
  border-radius: 20px !important;
  backdrop-filter: blur(14px);
  box-shadow: 0 10px 40px rgba(10, 4, 30, .55), inset 0 1px 0 rgba(255, 255, 255, .04);
  animation: fadeUp .55s ease both;
  transition: border-color .3s, box-shadow .3s;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover, [class*="st-key-card"]:hover {
  border-color: rgba(167, 139, 250, .45) !important;
  box-shadow: 0 14px 50px rgba(76, 29, 149, .35);
}
[class*="st-key-card"] { padding: 1.2rem 1.3rem !important; }
.card-title { font-size: 1.15rem; font-weight: 600; margin-bottom: .2rem; }
.card-sub { color: var(--muted); font-size: .9rem; margin-bottom: .6rem; }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  border-radius: 14px !important; border: 1px solid var(--line) !important;
  background: rgba(167, 139, 250, .08) !important; color: #EDE9FE !important;
  transition: transform .15s, box-shadow .25s, background .25s !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  transform: translateY(-2px); border-color: var(--violet) !important;
  box-shadow: 0 8px 24px var(--violet-glow);
}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
  background: linear-gradient(135deg, #8B5CF6, #C026D3) !important; border: none !important;
  font-weight: 600 !important; box-shadow: 0 6px 22px rgba(139, 92, 246, .45);
  background-size: 200% 200% !important; animation: gradientMove 5s ease infinite;
}

/* ---------- inputs ---------- */
.stTextInput input, .stTextArea textarea, [data-testid="stChatInput"] textarea {
  border-radius: 14px !important; background: rgba(13, 9, 25, .7) !important;
}
[data-baseweb="input"], [data-baseweb="textarea"] { border-radius: 14px !important; border-color: var(--line) !important; }
[data-baseweb="input"]:focus-within { box-shadow: 0 0 0 3px rgba(167, 139, 250, .25); }
[data-testid="stFileUploaderDropzone"] {
  border-radius: 16px !important; border: 1.5px dashed rgba(167, 139, 250, .4) !important;
  background: rgba(167, 139, 250, .05) !important;
}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #150E29, #0D0919) !important;
  border-right: 1px solid var(--line);
}
section[data-testid="stSidebar"] .stButton > button { justify-content: flex-start; text-align: left; }

/* ---------- thinking loader ---------- */
.thinking {
  display: flex; align-items: center; gap: .8rem; padding: 1.1rem 1.3rem;
  border-radius: 18px; background: var(--card); border: 1px solid var(--line);
  animation: fadeUp .4s ease both;
}
.thinking .emoji { font-size: 1.7rem; animation: bob 1.4s ease-in-out infinite; }
.dots { display: inline-flex; gap: 4px; margin-left: 4px; }
.dots i {
  width: 6px; height: 6px; border-radius: 50%; background: var(--violet);
  animation: blink 1.2s infinite; display: inline-block;
}
.dots i:nth-child(2) { animation-delay: .2s; } .dots i:nth-child(3) { animation-delay: .4s; }

/* ---------- agent pipeline ---------- */
.pipe { padding: 1.2rem 1.3rem; border-radius: 22px; background: var(--card); border: 1px solid var(--line);
        box-shadow: 0 10px 40px rgba(10, 4, 30, .55); }
.pipe-head { display: flex; align-items: center; gap: .6rem; font-size: 1.15rem; font-weight: 600; }
.pipe-head .emoji { font-size: 1.6rem; animation: bob 1.4s ease-in-out infinite; }
.pipe-head .timer { margin-left: auto; font-size: .85rem; color: var(--muted); font-weight: 400;
                    padding: .2rem .65rem; border: 1px solid var(--line); border-radius: 999px; }
.pipe-row { display: flex; align-items: stretch; gap: .35rem; margin: 1.1rem 0 .6rem; flex-wrap: wrap; }
.agent {
  flex: 1 1 110px; text-align: center; padding: .75rem .4rem; border-radius: 16px;
  border: 1px solid var(--line); background: rgba(13, 9, 25, .45); transition: all .4s;
  position: relative; overflow: hidden;
}
.agent .ic { font-size: 1.6rem; display: block; }
.agent .nm { font-weight: 600; font-size: .9rem; margin-top: .2rem; }
.agent .st { font-size: .72rem; color: var(--muted); margin-top: .1rem; }
.agent.wait { opacity: .45; }
.agent.done { border-color: rgba(134, 239, 172, .35); }
.agent.done .st { color: var(--ok); }
.agent.active {
  border-color: var(--violet); background: rgba(124, 58, 237, .18);
  box-shadow: 0 0 0 1px var(--violet), 0 0 28px var(--violet-glow);
  animation: pulse 1.8s ease-in-out infinite;
}
.agent.active .ic { animation: bob 1.2s ease-in-out infinite; }
.agent.active .st { color: #E9D5FF; }
.agent.active::after {
  content: ""; position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 30%, rgba(255, 255, 255, .09) 50%, transparent 70%);
  animation: sweep 1.8s linear infinite;
}
.arrow { align-self: center; color: rgba(167, 139, 250, .5); font-size: 1rem; }
.log { margin-top: .4rem; display: flex; flex-direction: column; gap: .35rem; }
.log div {
  font-size: .9rem; color: #D8D2EE; padding: .45rem .75rem; border-radius: 12px;
  background: rgba(167, 139, 250, .06); border-left: 3px solid var(--violet);
  animation: slideIn .45s ease both;
}
.round { font-size: .72rem; padding: .15rem .55rem; border-radius: 999px; background: rgba(240, 171, 252, .15);
         color: var(--pink); font-weight: 500; }

/* ---------- report ---------- */
.report-head { display: flex; align-items: center; gap: .6rem; flex-wrap: wrap; }
.badge { font-size: .75rem; padding: .22rem .65rem; border-radius: 999px; border: 1px solid var(--line);
         background: rgba(167, 139, 250, .1); color: #DDD6FE; }
.stMarkdown h1 { font-weight: 700 !important; }
.stMarkdown h2 { font-size: 1.5rem !important; color: #DDD6FE !important; border-bottom: 1px solid var(--line); padding-bottom: .3rem !important; }
.stMarkdown a { color: #C4B5FD !important; }
[data-testid="stChatMessage"] {
  background: rgba(167, 139, 250, .06); border: 1px solid var(--line); border-radius: 16px;
  animation: fadeUp .4s ease both;
}

/* ---------- keyframes ---------- */
@keyframes fadeUp  { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes slideIn { from { opacity: 0; transform: translateX(-12px); } to { opacity: 1; transform: none; } }
@keyframes float   { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-10px); } }
@keyframes bob     { 0%, 100% { transform: translateY(0) rotate(0); } 50% { transform: translateY(-4px) rotate(-6deg); } }
@keyframes blink   { 0%, 80%, 100% { opacity: .2; transform: scale(.8); } 40% { opacity: 1; transform: scale(1.1); } }
@keyframes pulse   { 0%, 100% { box-shadow: 0 0 0 1px var(--violet), 0 0 18px var(--violet-glow); }
                     50% { box-shadow: 0 0 0 1px var(--violet), 0 0 36px var(--violet-glow); } }
@keyframes sweep   { from { transform: translateX(-100%); } to { transform: translateX(100%); } }
@keyframes shimmer { from { background-position: 0% 50%; } to { background-position: 300% 50%; } }
@keyframes gradientMove { 0%, 100% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
</style>
"""
