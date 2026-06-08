"""
AI Study Tutor - Main Application Entry Point
"""
from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
from chat import chat_bp
from speech import speech_bp
from config import Config


def create_app():
    app = Flask(
        __name__,
        template_folder="."
    )

    app.config.from_object(Config)
    CORS(app)

    # API routes
    app.register_blueprint(chat_bp, url_prefix="/api")
    app.register_blueprint(speech_bp, url_prefix="/api")

    # Main page
    @app.route("/")
    def index():
        return render_template("index.html")

    # Serve CSS from project root
    @app.route("/style.css")
    def style():
        return send_from_directory(".", "style.css")

    # Serve JS from project root
    @app.route("/main.js")
    def script():
        return send_from_directory(".", "main.js")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
