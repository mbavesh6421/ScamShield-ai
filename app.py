import re, html, joblib, pandas as pd, streamlit as st
from pathlib import Path
from normalizer import normalize

APP_DIR = Path(__file__).resolve().parent

st.set_page_config(page_title="ScamShield AI", page_icon="🛡️", layout="centered")

st.markdown("""<style>
#MainMenu, footer, header {visibility:hidden;}
.block-container {padding-top:1.5rem; max-width:820px;}
.hero {background:linear-gradient(135deg,#0ea5e9 0%,#7c3aed 55%,#ec4899 100%); border-radius:22px; padding:28px 30px; margin-bottom:18px; box-shadow:0 10px 40px rgba(124,58,237,.35);}
.hero h1 {margin:0; font-size:2.3rem; color:#fff; letter-spacing:-.5px;}
.hero p {margin:6px 0 0; color:rgba(255,255,255,.9); font-size:1.02rem;}
.pills span {display:inline-block; background:rgba(255,255,255,.18); color:#fff; border-radius:999px; padding:4px 12px; margin:12px 6px 0 0; font-size:.8rem; backdrop-filter:blur(4px);}
.card {border-radius:20px; padding:22px 26px; margin:14px 0; border:1px solid rgba(255,255,255,.08);}
.card.scam {background:linear-gradient(135deg,rgba(239,68,68,.22),rgba(127,29,29,.25)); border-color:rgba(239,68,68,.6);}
.card.warn {background:linear-gradient(135deg,rgba(245,158,11,.22),rgba(120,53,15,.25)); border-color:rgba(245,158,11,.6);}
.card.safe {background:linear-gradient(135deg,rgba(16,185,129,.22),rgba(6,78,59,.25)); border-color:rgba(16,185,129,.6);}
.card .big {font-size:3rem; font-weight:800; line-height:1;}
.card .verdict {font-size:1.25rem; font-weight:700; margin-bottom:4px;}
.bar {height:12px; border-radius:99px; background:rgba(255,255,255,.12); overflow:hidden; margin-top:14px;}
.bar>div {height:100%; border-radius:99px;}
.chip {display:inline-block; padding:6px 14px; margin:4px 6px 4px 0; border-radius:999px; font-size:.85rem; font-weight:600; background:rgba(239,68,68,.18); color:#fca5a5; border:1px solid rgba(239,68,68,.5);}
.chip.ok {background:rgba(16,185,129,.15); color:#6ee7b7; border-color:rgba(16,185,129,.5);}
.mono {font-family:ui-monospace,monospace; background:#0f1530; border:1px dashed rgba(255,255,255,.2); padding:12px 14px; border-radius:12px; color:#a5f3fc; word-break:break-word;}
div.stButton>button {background:linear-gradient(90deg,#0ea5e9,#7c3aed); color:#fff; border:0; border-radius:12px; padding:.6rem 1.6rem; font-weight:700; width:100%;}
div.stButton>button:hover {filter:brightness(1.15); transform:translateY(-1px);}
textarea {border-radius:14px !important;}
</style>""", unsafe_allow_html=True)

@st.cache_resource
def load(): return joblib.load(APP_DIR / 'scamshield.joblib')
model = load()

URL = r'(https?://\S+|www\.\S+|\b\w+\.(?:com|net|xyz|top|info|in|click)\b|bit\.ly|tinyurl)'
RULES = [("⏰ Urgency pressure", r'\b(urgent|now|immediately|last chance|expires?|today|tonight|blocked|suspend\w*)\b'),
         ("🎁 Prize / money lure", r'\b(win|won|winner|prize|cash|free|reward|claim|lottery|cashback|refund|lakh)\b'),
         ("🔑 Asks for OTP / PIN / KYC", r'\b(otp|pin|password|cvv|kyc|verify|pan|aadhaar)\b'),
         ("🔗 Suspicious link", URL), ("☎️ Phone / contact bait", r'\b\d{8,}\b|whatsapp|telegram')]

st.markdown("""<div class="hero"><h1>🛡️ ScamShield AI</h1>
<p>Paste any SMS.  tell you if it's a scam.</p>
<div class="pills"><span>De-obfuscation engine</span><span>TF-IDF + Logistic Regression</span><span>KYC · OTP · UPI aware</span></div></div>""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["🔍 Scan a message", "📊 How well does it work?"])

with tab1:
    EX = {"✏️ Write my own": "",
          "🎁 Obfuscated prize": "C0ngratulati0ns! You w0n a fr33 pr!ze. Cl@im n0w: www.cl4im-now.top",
          "🏦 Bank KYC scam": "Your acc0unt will be bl0cked. Upd@te K.Y.C immediately: http://sbi-kyc.xyz",
          "💸 UPI refund scam": "Share the OTP 482913 to confirm your refund of Rs 4,999. Reply now",
          "✅ Legit bank OTP": "482913 is your OTP for HDFC login. Do not share it with anyone. -HDFC",
          "💬 Normal chat": "Hey, are we still meeting for lunch at 1? Bring the notes."}
    c = st.selectbox("Quick examples", list(EX))
    msg = st.text_area("Message to scan", EX[c], height=110, placeholder="Paste the suspicious SMS here…")
    if st.button("🛡️ Scan message") and msg.strip():
        n = normalize(msg); p = float(model.predict_proba([msg])[0][1])
        cls, col, icon, title, sub = (("scam", "#ef4444", "🚨", "Likely SCAM", "Do not click links, share OTPs or reply.") if p >= .75 else
                                      ("warn", "#f59e0b", "⚠️", "Suspicious", "Be careful — verify with the sender through an official channel.") if p >= .4 else
                                      ("safe", "#10b981", "✅", "Looks safe", "No strong scam patterns detected."))
        st.markdown(f"""<div class="card {cls}"><div style="display:flex;justify-content:space-between;align-items:center;gap:12px">
        <div><div class="verdict">{icon} {title}</div><div style="opacity:.85">{sub}</div></div>
        <div class="big" style="color:{col}">{p:.0%}</div></div>
        <div class="bar"><div style="width:{p*100:.0f}%;background:{col}"></div></div></div>""", unsafe_allow_html=True)
        st.markdown("##### Why was it flagged?")
        hits = [name for name, rx in RULES if re.search(rx, n, re.I)]
        st.markdown("".join(f'<span class="chip">{h}</span>' for h in hits) if hits
                    else '<span class="chip ok">No classic scam signals</span>', unsafe_allow_html=True)
        st.markdown("##### What the model actually saw")
        st.markdown(f'<div class="mono">{html.escape(n)}</div>', unsafe_allow_html=True)
        st.caption("Our normalizer undoes leetspeak, symbols and spaced letters before classification.")

with tab2:
    try:
        r1, r2 = pd.read_csv(APP_DIR / 'results.csv'), pd.read_csv(APP_DIR / 'results_india.csv')
        a = r2[(r2.model == "UCI + Indian data")].set_index('test')
        b = r2[(r2.model == "UCI only")].set_index('test')
        m1, m2, m3 = st.columns(3)
        m1.metric("Accuracy (UCI test)", f"{a.loc['UCI test (clean)','acc']:.1%}")
        m2.metric("Indian scams caught", f"{a.loc['Indian unseen templates','recall']:.0%}",
                  f"+{(a.loc['Indian unseen templates','recall']-b.loc['Indian unseen templates','recall'])*100:.0f} pts vs UCI-only")
        m3.metric("Precision", f"{a.loc['UCI test (clean)','precision']:.2f}")
        st.markdown("##### Spam recall as scammers disguise more words")
        st.line_chart(pd.read_csv(APP_DIR / 'sweep.csv').set_index('obfuscation'), color=["#ef4444", "#22d3ee"])
        st.markdown("##### Indian-context scams (unseen templates)")
        st.dataframe(r2.round(3), hide_index=True, width='stretch')
        with st.expander("Full model comparison (UCI SMS Spam)"):
            st.dataframe(r1.round(3), hide_index=True, width='stretch')
        st.caption("Indian data is synthetic and template-generated; real-world accuracy will be lower.")
    except FileNotFoundError:
        st.info("Run `python model.py` and `python india_experiment.py` first.")
