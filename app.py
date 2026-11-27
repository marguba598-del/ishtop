import os
import threading

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory, session
from werkzeug.security import check_password_hash

load_dotenv()

import db  # noqa: E402
from bot import start_bot  # noqa: E402

app = Flask(__name__, static_folder="static", static_url_path="")
app.secret_key = os.getenv("SECRET_KEY", "iltimos-buni-ozgartiring")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

SYSTEM_PROMPT = (
    "Sen IshTop saytining karyera yordamchisisan. O'zbek tilida, qisqa va aniq javob ber. "
    "Rezyume yozish, suhbatga tayyorlanish, kasb tanlash va ish qidirish bo'yicha maslahat berasan. "
    "Ish topishga aloqasi yo'q savollarga muloyimlik bilan rad javobini ber."
)


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/config")
def config():
    return jsonify(bot=os.getenv("BOT_USERNAME", ""), stats=db.stats())


@app.get("/api/me")
def me():
    uid = session.get("uid")
    user = db.get_user(uid) if uid else None
    if not user:
        return jsonify(user=None)
    return jsonify(user={"login": user["login"], "name": user["name"]}, applied=db.applied_ids(uid))


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    user = db.get_user_by_login((data.get("login") or "").strip())
    if not user or not check_password_hash(user["password_hash"], data.get("password") or ""):
        return jsonify(error="Login yoki parol noto'g'ri"), 401
    session["uid"] = user["id"]
    return jsonify(ok=True)


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/jobs")
def jobs():
    return jsonify(db.list_jobs())


@app.post("/api/apply")
def apply():
    uid = session.get("uid")
    if not uid:
        return jsonify(error="Avval tizimga kiring"), 401
    job_id = (request.get_json(silent=True) or {}).get("job_id")
    result = db.apply_job(uid, job_id)
    if result is None:
        return jsonify(error="Vakansiya topilmadi"), 404
    return jsonify(ok=True, new=result)


@app.post("/api/chat")
def chat():
    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not key or key.startswith("Google_AI"):
        return jsonify(reply="Gemini kaliti sozlanmagan.", debug=".env faylida GEMINI_API_KEY ni to'ldiring va dasturni qayta ishga tushiring")
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()[:1000]
    if not message:
        return jsonify(reply="Savolingizni yozing.")
    contents = []
    for h in (data.get("history") or [])[-10:]:
        role = "model" if h.get("role") == "model" else "user"
        contents.append({"role": role, "parts": [{"text": str(h.get("text", ""))[:1000]}]})
    contents.append({"role": "user", "parts": [{"text": message}]})
    body = {"systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]}, "contents": contents}
    models = [os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), "gemini-2.5-flash", "gemini-flash-latest", "gemini-2.0-flash"]
    last = ""
    for model in dict.fromkeys(m for m in models if m):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            r = requests.post(url, headers={"x-goog-api-key": key}, json=body, timeout=40)
            if r.status_code == 200:
                parts = r.json()["candidates"][0]["content"]["parts"]
                return jsonify(reply="".join(p.get("text", "") for p in parts))
            last = f"{model}: {r.status_code} {r.text[:160]}"
            print("[GEMINI]", last)
            if r.status_code in (400, 401, 403):
                break
        except Exception as e:  # noqa: BLE001
            last = f"{model}: {e}"
            print("[GEMINI] xato:", last)
    return jsonify(reply="Kechirasiz, Gemini javob bera olmadi.", debug=last)


if __name__ == "__main__":
    db.init()
    threading.Thread(target=start_bot, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
