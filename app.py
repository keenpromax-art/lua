import os
import random
import tempfile
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Number Quest", page_icon="🎮", layout="wide")

try:
    UPLOAD_DIR = Path("uploads")
    UPLOAD_DIR.mkdir(exist_ok=True)
except OSError:
    UPLOAD_DIR = Path(tempfile.gettempdir()) / "fileshare-uploads"
    UPLOAD_DIR.mkdir(exist_ok=True)

try:
    PASSWORD = st.secrets.get("APP_PASSWORD", "") or os.getenv("APP_PASSWORD", "")
except Exception:
    PASSWORD = os.getenv("APP_PASSWORD", "")
PASSWORD = PASSWORD or "changeme"
ACCESS_CODE = "041426"

if not st.session_state.get("auth"):
    st.title("🎮 Number Quest")
    st.write("Climb levels by guessing the hidden number. Fewer tries = more points!")

    def new_round(level):
        st.session_state.level = level
        st.session_state.hi = 10 * 2 ** (level - 1)
        st.session_state.secret = random.randint(1, st.session_state.hi)
        st.session_state.tries_left = 3 + level
        st.session_state.history = []

    if "level" not in st.session_state:
        st.session_state.score = 0
        st.session_state.streak = 0
        new_round(1)

    lvl, hi = st.session_state.level, st.session_state.hi
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Level", lvl)
    c2.metric("Range", f"1–{hi}")
    c3.metric("Tries left", st.session_state.tries_left)
    c4.metric("Score", st.session_state.score)
    if st.session_state.streak:
        st.caption(f"🔥 Streak: {st.session_state.streak}")

    guess = st.text_input("Your guess")
    if st.button("Guess"):
        code = guess.strip()
        if code in (ACCESS_CODE, PASSWORD):
            st.session_state.auth = True
            st.rerun()
        elif code.isdigit() and 1 <= int(code) <= hi:
            n = int(code)
            st.session_state.history.append(n)
            st.session_state.tries_left -= 1
            if n == st.session_state.secret:
                pts = st.session_state.tries_left * 10 + lvl * 20
                st.session_state.score += pts
                st.session_state.streak += 1
                st.success(f"🎉 Level {lvl} cleared! +{pts} pts. Level {lvl + 1} unlocked — range 1–{hi * 2}.")
                new_round(lvl + 1)
            elif st.session_state.tries_left <= 0:
                st.error(f"💥 Out of tries! The number was {st.session_state.secret}. Streak reset — same level, new number.")
                st.session_state.streak = 0
                new_round(lvl)
            elif n < st.session_state.secret:
                st.info("Too low — try a bigger number ⬆")
            else:
                st.info("Too high — try a smaller number ⬇")
        else:
            st.info(f"Hmm, enter a number between 1 and {hi}.")
    if st.session_state.history:
        st.caption("Guesses: " + ", ".join(map(str, st.session_state.history)))
    if st.button("Restart game"):
        st.session_state.score = 0
        st.session_state.streak = 0
        new_round(1)
        st.rerun()
    st.stop()

if st.button("Logout"):
    st.session_state.auth = False
    st.rerun()

# --- Upload (Excel-first; files are stored/downloaded byte-for-byte) ---
if "upload_key" not in st.session_state:
    st.session_state.upload_key = 0
uploaded_files = st.file_uploader(
    "Upload Excel / PDF / TXT / HTML file(s)",
    type=["xlsx", "xlsm", "xls", "csv", "pdf", "txt", "html", "htm"],
    accept_multiple_files=True,
    key=f"uploader-{st.session_state.upload_key}",
)
if uploaded_files:
    for uploaded in uploaded_files:
        dest = UPLOAD_DIR / Path(uploaded.name).name
        dest.write_bytes(uploaded.getvalue())
    st.toast(f"Saved {len(uploaded_files)} file(s) — now download it on your other laptop.")
    # Rotate the widget key so the uploader clears instead of re-saving on rerun.
    st.session_state.upload_key += 1
    st.rerun()

# --- Files ---
files = sorted(UPLOAD_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
st.subheader(f"Files ({len(files)})")
if not files:
    st.info("No files yet. Upload one above.")
for f in files:
    c1, c2, c3, c4 = st.columns([4, 1, 1, 1])
    c1.write(f"**{f.name}** — {f.stat().st_size/1024:.0f} KB")
    c2.download_button("⬇ Download", data=f.read_bytes(), file_name=f.name, key=f"dl-{f.name}")
    if c3.button("Delete", key=f"del-{f.name}"):
        f.unlink()
        st.rerun()
