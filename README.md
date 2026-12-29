# FileShare (Streamlit)

Upload a file from your office laptop, download it on your personal laptop (and vice versa).

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Open the URL shown (default `http://localhost:8501`). Password: `changeme` unless `APP_PASSWORD` is set.

## Use from both laptops (recommended)
Streamlit only serves whoever can reach that one machine. To open it from both laptops over the internet, host it free:

1. Push this folder to a new GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app → pick the repo, main file `app.py`.
3. In the app's **Settings → Secrets**, add:
   ```
   APP_PASSWORD = "your-strong-password"
   ```
4. Deploy. You get a public URL like `yourapp.streamlit.app` — open it on both laptops, log in with that password, upload/download.

Files land in `uploads/` on the server. Treat it as a shuttle, not permanent storage: on Streamlit Cloud they can vanish on reboot/redeploy, so delete after transfer.

## Notes
- Max upload per file: Streamlit default 200 MB.
- Anyone with the URL + password can download your files — keep the password private, don't share the URL.
- Alternative to Streamlit Cloud: run it on one laptop behind Tailscale/your VPN and browse to that machine's IP from the other.
