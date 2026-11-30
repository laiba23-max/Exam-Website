import random
import time
import pandas as pd
import streamlit as st
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="ExamPro", page_icon="🎓", layout="wide")

# ---------- Custom CSS ----------
st.markdown("""
<style>
.hero {background: linear-gradient(135deg,#4f46e5,#9333ea);
       padding: 2rem; border-radius: 16px; color: white; margin-bottom: 1.5rem;}
.hero h1 {margin: 0; font-size: 2.2rem;}
.card {border: 1px solid #e5e7eb; border-radius: 12px; padding: 1rem 1.2rem;
       margin-bottom: 1rem; background: rgba(127,127,127,0.06);}
.timer {font-size: 1.6rem; font-weight: 700; color: #ef4444; text-align: center;}
.stButton>button {border-radius: 10px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

# ---------- Question Bank (apne questions yahan add karein) ----------
QUESTION_BANK = {
    "Python": [
        {"q": "Python mein list banane ke liye kya use hota hai?",
         "options": ["()", "[]", "{}", "<>"], "answer": "[]"},
        {"q": "len([1,2,3]) ka output kya hai?",
         "options": ["2", "3", "4", "Error"], "answer": "3"},
        {"q": "Python kis type ki language hai?",
         "options": ["Compiled", "Interpreted", "Assembly", "Machine"], "answer": "Interpreted"},
        {"q": "Function define karne ka keyword?",
         "options": ["func", "define", "def", "function"], "answer": "def"},
    ],
    "General Knowledge": [
        {"q": "Pakistan ka darul hukumat kaun sa hai?",
         "options": ["Lahore", "Karachi", "Islamabad", "Quetta"], "answer": "Islamabad"},
        {"q": "Sab se bara sayyara kaun sa hai?",
         "options": ["Earth", "Mars", "Jupiter", "Venus"], "answer": "Jupiter"},
        {"q": "Pani ka chemical formula?",
         "options": ["CO2", "H2O", "O2", "NaCl"], "answer": "H2O"},
    ],
}
PASS_PERCENT = 50

# ---------- Session State ----------
defaults = {"stage": "home", "name": "", "subject": None, "questions": [],
            "end_time": 0, "answers": {}, "taken": 0}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)

def start_exam(name, subject, minutes):
    qs = random.sample(QUESTION_BANK[subject], len(QUESTION_BANK[subject]))
    st.session_state.update(
        stage="exam", name=name, subject=subject, questions=qs,
        end_time=time.time() + minutes * 60, answers={}, total_secs=minutes * 60)

def finish_exam():
    qs = st.session_state.questions
    st.session_state.answers = {i: st.session_state.get(f"q_{i}") for i in range(len(qs))}
    st.session_state.taken = int(st.session_state.total_secs - max(0, st.session_state.end_time - time.time()))
    st.session_state.stage = "result"

# ---------- Sidebar ----------
with st.sidebar:
    st.title("🎓 ExamPro")
    st.caption("Online Examination System")
    if st.session_state.stage != "home":
        st.write(f"👤 **{st.session_state.name}**")
        st.write(f"📘 {st.session_state.subject}")
    st.markdown("---")
    st.caption("© 2026 ExamPro")

# ---------- HOME ----------
if st.session_state.stage == "home":
    st.markdown('<div class="hero"><h1>🎓 ExamPro</h1>'
                '<p>Smart, fast aur secure online exam platform</p></div>',
                unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])
    with c1:
        with st.container(border=True):
            name = st.text_input("Aap ka naam")
            subject = st.selectbox("Subject select karein", list(QUESTION_BANK))
            minutes = st.slider("Exam ka time (minutes)", 1, 60, 5)
            if st.button("🚀 Exam Shuru Karein", type="primary", use_container_width=True):
                if name.strip():
                    start_exam(name.strip(), subject, minutes)
                    st.rerun()
                else:
                    st.warning("Pehle apna naam likhein.")
    with c2:
        st.markdown('<div class="card"><b>📌 Hidayat</b><br>'
                    '• Har sawal ka aik hi jawab<br>'
                    '• Time khatam hone par exam auto-submit<br>'
                    f'• Pass marks: {PASS_PERCENT}%</div>', unsafe_allow_html=True)

# ---------- EXAM ----------
elif st.session_state.stage == "exam":
    st_autorefresh(interval=1000, key="tick")
    remaining = int(st.session_state.end_time - time.time())
    if remaining <= 0:
        finish_exam()
        st.rerun()

    qs = st.session_state.questions
    top1, top2 = st.columns([3, 1])
    top1.subheader(f"📝 {st.session_state.subject} Exam")
    top2.markdown(f'<div class="timer">⏱ {remaining//60:02d}:{remaining%60:02d}</div>',
                  unsafe_allow_html=True)

    answered = sum(1 for i in range(len(qs)) if st.session_state.get(f"q_{i}"))
    st.progress(answered / len(qs), text=f"{answered}/{len(qs)} sawalat ke jawab diye")

    for i, item in enumerate(qs):
        with st.container(border=True):
            st.markdown(f"**Q{i+1}. {item['q']}**")
            st.radio("Options", item["options"], index=None,
                     key=f"q_{i}", label_visibility="collapsed")

    if st.button("✅ Submit Exam", type="primary", use_container_width=True):
        finish_exam()
        st.rerun()

# ---------- RESULT ----------
else:
    qs, ans = st.session_state.questions, st.session_state.answers
    rows, score = [], 0
    for i, item in enumerate(qs):
        given = ans.get(i)
        ok = given == item["answer"]
        score += ok
        rows.append({"Sawal": item["q"], "Aap ka jawab": given or "—",
                     "Sahi jawab": item["answer"], "Natija": "✅" if ok else "❌"})
    percent = round(score / len(qs) * 100, 1)
    passed = percent >= PASS_PERCENT

    st.markdown('<div class="hero"><h1>📊 Exam Result</h1></div>', unsafe_allow_html=True)
    if passed:
        st.success(f"🎉 Mubarak ho {st.session_state.name}! Aap PASS ho gaye.")
        st.balloons()
    else:
        st.error(f"{st.session_state.name}, is dafa aap FAIL hue. Dobara koshish karein!")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Score", f"{score}/{len(qs)}")
    m2.metric("Percentage", f"{percent}%")
    m3.metric("Sahi / Ghalat", f"{score} / {len(qs)-score}")
    m4.metric("Time", f"{st.session_state.taken//60}m {st.session_state.taken%60}s")

    df = pd.DataFrame(rows)
    st.subheader("Detailed Review")
    st.dataframe(df, use_container_width=True, hide_index=True)

    b1, b2 = st.columns(2)
    b1.download_button("⬇️ Result CSV Download", df.to_csv(index=False).encode("utf-8"),
                       "result.csv", "text/csv", use_container_width=True)
    if b2.button("🔄 Naya Exam", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
