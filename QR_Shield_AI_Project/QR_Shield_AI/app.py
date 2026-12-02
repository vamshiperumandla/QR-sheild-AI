from pathlib import Path
import sqlite3
from datetime import datetime, timezone
import cv2
import joblib
import pandas as pd
import streamlit as st
from features import extract_features, explain_url, FEATURE_NAMES

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "qr_shield_rf.joblib"
DB_PATH = ROOT / "data" / "scans.db"
QUARANTINE = ROOT / "quarantine"
QUARANTINE.mkdir(exist_ok=True)

st.set_page_config(page_title="QR Shield AI", page_icon="🛡️", layout="wide")

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scanned_at TEXT, url TEXT, verdict TEXT, confidence REAL,
        action TEXT, image_name TEXT
    )""")
    con.commit()
    return con

def decode_qr(image_bytes):
    import numpy as np
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        return None
    detector = cv2.QRCodeDetector()
    value, points, _ = detector.detectAndDecode(image)
    return value.strip() if value else None

def log_scan(url, verdict, confidence, action, image_name):
    con = db()
    con.execute("INSERT INTO scans(scanned_at,url,verdict,confidence,action,image_name) VALUES(?,?,?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(), url, verdict,
                 float(confidence), action, image_name))
    con.commit()
    con.close()

def load_model():
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)

st.title("🛡️ QR Shield AI")
st.caption("AI-assisted QR phishing screening with explainable indicators and safe quarantine.")
model = load_model()
if model is None:
    st.error("Model not found. Run `python train_model.py` in the project folder, then refresh.")
    st.stop()

with st.sidebar:
    st.header("Project controls")
    st.info("This prototype analyses URL text only. It never opens, follows, or visits the extracted URL.")
    st.warning("A model result is a screening signal, not proof that a website is safe or malicious.")
    st.write("Model: Random Forest")
    st.write("XAI: feature importance + URL indicators")

uploaded = st.file_uploader("Upload a QR code image", type=["png", "jpg", "jpeg", "bmp"])
if uploaded:
    image_bytes = uploaded.getvalue()
    st.image(image_bytes, caption="Uploaded QR image", width=250)
    url = decode_qr(image_bytes)
    if not url:
        st.error("No readable QR code was found. Try a clear PNG/JPG image.")
    else:
        st.subheader("Decoded content")
        st.code(url)
        feats = extract_features(url)
        X = pd.DataFrame([[feats[k] for k in FEATURE_NAMES]], columns=FEATURE_NAMES)
        probabilities = model.predict_proba(X)[0]
        classes = list(model.classes_)
        phishing_index = classes.index(1) if 1 in classes else int(model.predict(X)[0])
        score = float(probabilities[phishing_index])
        prediction = int(model.predict(X)[0])
        if prediction == 1:
            verdict = "POTENTIALLY PHISHING"
            action = "QUARANTINED"
            st.error(f"⚠️ {verdict} — model score: {score:.1%}")
            st.write("Mitigation: image is placed in local quarantine and the URL is not opened.")
            safe_name = Path(uploaded.name).name.replace("..", "_")
            (QUARANTINE / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{safe_name}").write_bytes(image_bytes)
        else:
            verdict = "LOW RISK"
            action = "WARNING DISPLAYED"
            st.success(f"Lower-risk indicators — model score for phishing: {score:.1%}")
            st.write("This does not guarantee that the destination is safe. Verify it independently.")
        st.subheader("Explainable AI")
        st.write("Reasons and indicators:")
        for reason in explain_url(url, feats):
            st.write("•", reason)
        importances = pd.Series(model.feature_importances_, index=FEATURE_NAMES).sort_values(ascending=False).head(8)
        st.bar_chart(importances)
        st.caption("Global model feature importance is shown above; URL-specific indicators are listed separately.")
        with st.expander("View extracted features"):
            st.dataframe(pd.DataFrame([feats]), use_container_width=True)
        log_scan(url, verdict, score, action, uploaded.name)

st.divider()
st.subheader("Scan history")
con = db()
history = pd.read_sql_query("SELECT id, scanned_at, url, verdict, confidence, action, image_name FROM scans ORDER BY id DESC LIMIT 100", con)
con.close()
if history.empty:
    st.info("No scans recorded yet.")
else:
    st.dataframe(history, use_container_width=True)
    st.download_button("Download scan history CSV", history.to_csv(index=False).encode("utf-8"),
                       file_name="qr_shield_scan_history.csv", mime="text/csv")
