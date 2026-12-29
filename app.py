import os
from pathlib import Path

import streamlit as st

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

try:
    PASSWORD = st.secrets.get("APP_PASSWORD", "") or os.getenv("APP_PASSWORD", "")
except Exception:
    PASSWORD = os.getenv("APP_PASSWORD", "")
PASSWORD = PASSWORD or "changeme"

st.set_page_config(page_title="FileShare", page_icon="📁", layout="wide")
st.title("📁 FileShare — Office ↔ Personal")
st.caption("Upload on one laptop, download on the other.")

if not st.session_state.get("auth"):
    if PASSWORD == "changeme":
        st.warning("No password set — using default `changeme`. Set `APP_PASSWORD` in secrets/env before deploying.")
    pw = st.text_input("Password", type="password")
    if st.button("Login"):
        if pw == PASSWORD:
            st.session_state.auth = True
            st.rerun()
        else:
            st.error("Wrong password")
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
