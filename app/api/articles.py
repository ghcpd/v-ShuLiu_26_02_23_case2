from flask import Blueprint, request, jsonify
from app.services import list_articles, get_article, save_article, edit_article, remove_article

articles_bp = Blueprint("articles", __name__)


@articles_bp.route("/", methods=["GET"])
def get_articles():
    articles = list_articles()
    return jsonify(articles)


@articles_bp.route("/<int:article_id>", methods=["GET"])
def get_single_article(article_id):
    article = get_article(article_id)
    if article is None:
        return jsonify({"error": "Not found"}), 404
    return jsonify(article)


@articles_bp.route("/", methods=["POST"])
def create_new_article():
    data = request.get_json()
    if not data or "title" not in data or "content" not in data:
        return jsonify({"error": "title and content are required"}), 400

    # NOTE: we just trust the author field from the request for now
    # should validate against logged-in user once auth is solid
    author = data.get("author", "anonymous")
    tags = data.get("tags", [])
    save_article(data["title"], data["content"], author, tags)
    return jsonify({"status": "created"}), 201


@articles_bp.route("/<int:article_id>", methods=["PUT"])
def update_existing_article(article_id):
    data = request.get_json()
    title = data.get("title")
    content = data.get("content")
    tags = data.get("tags")
    try:
        edit_article(article_id, title, content, tags)
    except ValueError as e:
        return {"error": str(e)}, 404
    return {"status": "updated"}


@articles_bp.route("/<int:article_id>", methods=["DELETE"])
def delete_existing_article(article_id):
    remove_article(article_id)
    return {"status": "deleted"}
