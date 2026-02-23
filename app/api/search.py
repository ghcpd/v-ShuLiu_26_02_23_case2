from flask import Blueprint, request, jsonify
from app.db import get_connection

search_bp = Blueprint("search", __name__)


@search_bp.route("/", methods=["GET"])
def search_articles():
    q = request.args.get("q", "")
    if not q:
        return jsonify([])

    # Simple LIKE-based search — works for now but won't scale
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, title, author, tags, updated_at FROM articles WHERE title LIKE ? OR content LIKE ?",
        (f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    results = [dict(r) for r in rows]
    return jsonify(results)


# --- Elasticsearch integration (WIP) ---
#
# from elasticsearch import Elasticsearch
# ES_HOST = os.environ.get("ES_HOST", "localhost:9200")
# es_client = None
#
# def get_es_client():
#     global es_client
#     if es_client is None:
#         es_client = Elasticsearch([ES_HOST])
#     return es_client
#
# def search_es(query_text):
#     es = get_es_client()
#     body = {"query": {"multi_match": {"query": query_text, "fields": ["title", "content"]}}}
#     resp = es.search(index="teamwiki_articles", body=body)
#     return resp["hits"]["hits"]
#
# TODO: decide if we actually need ES or if FTS5 in SQLite is enough
# @kai opened issue #7 about this
