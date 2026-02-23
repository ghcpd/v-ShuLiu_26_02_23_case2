from flask import Flask
from app.api.articles import articles_bp
from app.api.users import users_bp
from app.api.search import search_bp
from app.db import init_db
import os

app = Flask(__name__)
app.secret_key = os.environ.get("TEAMWIKI_SECRET", "dev-secret-key-change-me")

app.register_blueprint(articles_bp, url_prefix="/api/articles")
app.register_blueprint(users_bp, url_prefix="/api/users")
app.register_blueprint(search_bp, url_prefix="/api/search")


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("TEAMWIKI_PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
