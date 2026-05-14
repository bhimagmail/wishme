# ✨ WishMagic — Streamlit Wisher App

Send beautiful animated wishes to anyone via a shareable link.

## Features
- 8 occasion types: Birthday 🎂, Anniversary 💑, Graduation 🎓, New Year 🎊, Promotion 💼, Festival 🌸, Just Love ❤️, Get Well 🏥
- Unique canvas animations per occasion (confetti, hearts, fireworks, graduation caps…)
- Wish is encoded entirely in the URL — no database needed
- Instant live preview before sharing
- One-click link copy

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open **http://localhost:8501**

## How it works

1. **Sender** fills the form → clicks *Generate Wish Link*  
2. The wish data is base64-encoded and appended as `?wish=...`  
3. **Receiver** opens the link → sees the full-screen animated card

## Deploy free on Streamlit Community Cloud

1. Push this folder to a GitHub repo  
2. Go to https://share.streamlit.io → *New app* → point to `app.py`  
3. Done — share the public URL!
