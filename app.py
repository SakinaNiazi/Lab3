"""uge-shop - a deliberately insecure Flask service for the TP3 DevSecOps lab.
DO NOT DEPLOY. Every flaw here is intentional and documented in the teacher solution."""
from werkzeug.security import generate_password_hash
import os
import sqlite3
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]
PAYMENT_API_TOKEN_FILE = os.getenv(
    "PAYMENT_API_TOKEN_FILE", "/run/secrets/payment_api_token"
)

try:
    with open(PAYMENT_API_TOKEN_FILE) as f:
        PAYMENT_API_TOKEN = f.read().strip()
except FileNotFoundError:
    PAYMENT_API_TOKEN = os.getenv("PAYMENT_API_TOKEN", "")

DB = "shop.db"


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


@app.route("/register", methods=["POST"])
def register():
    u, p = request.form["user"], request.form["password"]
    h = generate_password_hash(p)
    with db() as con:
        con.execute("INSERT INTO users(name, pwd) VALUES (?, ?)", (u, h))
    return "ok"


@app.route("/products")
def products():
    q = request.args.get("q", "")
    with db() as con:
        rows = con.execute("SELECT id, name, price FROM products WHERE name LIKE ?", (f"%{q}%",)).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/pay", methods=["POST"])
def pay():
    r = requests.post("https://payments.example/charge", json=request.json,
                      headers={"Authorization": f"Bearer {PAYMENT_API_TOKEN}"}, verify=True, timeout=5)
    return r.text, r.status_code

@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
