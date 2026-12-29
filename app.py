import os
import random
from pathlib import Path

import streamlit as st

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

try:
    PASSWORD = st.secrets.get("APP_PASSWORD", "") or os.getenv("APP_PASSWORD", "")
except Exception:
    PASSWORD = os.getenv("APP_PASSWORD", "")
PASSWORD = PASSWORD or "changeme"
ACCESS_CODE = "041426"

st.set_page_config(page_title="Number Quest", page_icon="🎮", layout="wide")

if not st.session_state.get("auth"):
    st.title("🎮 Number Quest")
    st.write("I picked a number between 1 and 10. Can you guess it?")
    if "secret" not in st.session_state:
        st.session_state.secret = random.randint(1, 10)
        st.session_state.tries = 0
    guess = st.text_input("Your guess")
    if st.button("Guess"):
        code = guess.strip()
        if code in (ACCESS_CODE, PASSWORD):
            st.session_state.auth = True
            st.rerun()
        elif code.isdigit() and 1 <= int(code) <= 10:
            st.session_state.tries += 1
            if int(code) == st.session_state.secret:
                st.success(f"🎉 Correct in {st.session_state.tries} tries! Click New game to play again.")
                st.session_state.secret = random.randint(1, 10)
                st.session_state.tries = 0
            elif int(code) < st.session_state.secret:
                st.info("Too low — try a bigger number ⬆")
            else:
                st.info("Too high — try a smaller number ⬇")
        else:
            st.info("Hmm, enter a number between 1 and 10.")
    if st.button("New game"):
        st.session_state.secret = random.randint(1, 10)
        st.session_state.tries = 0
        st.rerun()
    st.stop()

if st.button("Logout"):
    st.session_state.auth = False
    st.rerun()

# --- Upload ---
uploaded = st.file_uploader("Upload a file", type=None)
if uploaded:
    dest = UPLOAD_DIR / Path(uploaded.name).name
    dest.write_bytes(uploaded.getvalue())
    st.success(f"Saved `{dest.name}` ({len(uploaded.getvalue())/1024:.0f} KB) — now download it on your other laptop.")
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
