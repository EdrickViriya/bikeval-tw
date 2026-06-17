"""
Web app + small JSON API.

Two things a user can do:
  1. type in a bike's specs and get an estimated fair price
  2. browse listings the model thinks are underpriced right now

Run:
    python src/api/app.py
then open http://localhost:5000
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from flask import Flask, request, jsonify, render_template
from src.process import build_model, store

app = Flask(__name__)

# load the trained model once at startup
try:
    BUNDLE = build_model.load_model()
except Exception:
    BUNDLE = None  # run scripts/run_pipeline.py first


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/estimate", methods=["POST"])
def estimate():
    if BUNDLE is None:
        return jsonify({"error": "model not trained, run run_pipeline.py"}), 503
    data = request.get_json(force=True)
    spec = {
        "brand": data.get("brand", "unknown"),
        "frame": data.get("frame", "unknown"),
        "groupset": data.get("groupset", "unknown"),
        "condition": data.get("condition", "used"),
        "model_year": int(data.get("model_year", 2020)),
        "price_twd": int(data.get("price_twd", 0)),
    }
    out = build_model.predict_one(spec, BUNDLE)
    asking = spec["price_twd"]
    verdict = "no asking price given"
    if asking > 0:
        if out["deal_score"] > 0.12:
            verdict = "looks underpriced — good deal"
        elif out["deal_score"] < -0.12:
            verdict = "looks overpriced"
        else:
            verdict = "priced about right"
    return jsonify({
        "predicted_twd": round(out["predicted_twd"]),
        "deal_score": round(out["deal_score"], 3),
        "verdict": verdict,
    })


@app.route("/api/deals")
def deals():
    conn = store.get_conn()
    out = store.top_deals(conn, limit=25)
    conn.close()
    return jsonify(out)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
