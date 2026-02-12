"""Web interface for BFSI social agent."""
from flask import Flask, render_template, request, jsonify
from src.config import ProjectConfig
from src.agent.runner import SocialAgent
import os

app = Flask(__name__)
cfg = ProjectConfig.load()
agent = SocialAgent(cfg)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.json
    platform = data.get("platform", "linkedin")
    request_text = data.get("request", "")
    include_news = data.get("include_news", True)

    if not request_text:
        return jsonify({"error": "Request text required"}), 400

    try:
        output = agent.generate_post(
            platform=platform,
            request=request_text,
            include_news=include_news,
            save=False,
        )
        return jsonify({"content": output})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/platforms", methods=["GET"])
def platforms():
    return jsonify({"platforms": ["linkedin", "instagram", "x"]})


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
