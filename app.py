import os
from flask import Flask, jsonify, request, render_template, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func

DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_NAME = os.getenv("POSTGRES_DB", "quotes_db")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = os.getenv("SECRET_KEY", "supersecretkey123")

app.config["SQLALCHEMY_DATABASE_URI"] = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Quote(db.Model):
    __tablename__ = "quotes"
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/quote/random")
def random_quote():
    seen = session.get("seen_ids", [])
    
    q = Quote.query.filter(~Quote.id.in_(seen)).order_by(func.random()).first()

    if not q:
        session["seen_ids"] = []
        return jsonify({"text": "Все цитаты показаны", "author": ""})

    session["seen_ids"] = seen + [q.id]

    return jsonify({"text": q.text, "author": q.author})

@app.route("/api/quote", methods=["POST"])
def add_quote():
    data = request.get_json() or {}
    text = data.get("text")
    author = data.get("author")
    if not text:
        return jsonify({"error": "text required"}), 400
    q = Quote(text=text, author=author)
    db.session.add(q)
    db.session.commit()
    return jsonify({"id": q.id, "text": q.text, "author": q.author}), 201

@app.route("/health")
def health():
    return "200", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
