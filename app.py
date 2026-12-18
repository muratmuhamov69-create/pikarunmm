from flask import Flask, render_template, request, jsonify
import hashlib
import base64
import re
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/hash", methods=["POST"])
def generate_hash():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    if not text:
        return jsonify({"error": "Metin boş olamaz."}), 400

    encoded = text.encode("utf-8")
    return jsonify({
        "md5": hashlib.md5(encoded).hexdigest(),
        "sha1": hashlib.sha1(encoded).hexdigest(),
        "sha256": hashlib.sha256(encoded).hexdigest(),
    })


@app.route("/api/base64", methods=["POST"])
def process_base64():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    mode = data.get("mode", "encode")

    try:
        if mode == "encode":
            result = base64.b64encode(text.encode("utf-8")).decode("utf-8")
        elif mode == "decode":
            result = base64.b64decode(text.encode("utf-8")).decode("utf-8")
        else:
            return jsonify({"error": "Geçersiz mod."}), 400
        return jsonify({"result": result})
    except Exception:
        return jsonify({"error": "Geçersiz Base64 verisi!"}), 400


@app.route("/api/password-check", methods=["POST"])
def password_check():
    data = request.get_json(silent=True) or {}
    pwd = data.get("password", "")
    score = 0
    tips = []

    if len(pwd) >= 8:
        score += 1
    else:
        tips.append("En az 8 karakter olmalı.")

    if len(pwd) >= 12:
        score += 1

    if re.search(r"[A-Z]", pwd):
        score += 1
    else:
        tips.append("Büyük harf ekle.")

    if re.search(r"[a-z]", pwd):
        score += 1
    else:
        tips.append("Küçük harf ekle.")

    if re.search(r"[0-9]", pwd):
        score += 1
    else:
        tips.append("Rakam ekle.")

    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", pwd):
        score += 1
    else:
        tips.append("Özel karakter (!@#$ vb.) ekle.")

    if score <= 2:
        level = "Zayıf"
    elif score <= 4:
        level = "Orta"
    else:
        level = "Güçlü"

    return jsonify({
        "score": score,
        "max_score": 6,
        "level": level,
        "tips": tips,
    })


@app.route("/api/lookup-mock", methods=["POST"])
def lookup_mock():
    data = request.get_json(silent=True) or {}
    query = (data.get("query") or "").strip()
    lookup_type = data.get("type", "phone")

    if not query:
        return jsonify({
            "found": False,
            "code": "ERR_EMPTY_INPUT",
            "message": "Sorgulama için numara veya adres girilmedi."
        }), 400

    return jsonify({
        "found": False,
        "code": "404_NOT_FOUND",
        "type": lookup_type,
        "message": "Kayıt bulunamadı."
    }), 404


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    app.run(host=host, port=port, debug=debug_mode)