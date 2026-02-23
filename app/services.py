from app.db import (
    get_article_by_id,
    get_all_articles,
    create_article,
    update_article,
    delete_article,
)
from app.utils.markdown_parser import render_markdown
from datetime import datetime


def list_articles():
    articles = get_all_articles()
    return articles


def get_article(article_id):
    article = get_article_by_id(article_id)
    if article is None:
        return None
    # render markdown to html for display
    article["content_html"] = render_markdown(article["content"])
    return article


def save_article(title, content, author, tags=None):
    tag_str = ",".join(tags) if tags else ""
    create_article(title, content, author, tags=tag_str)
    return True


def edit_article(article_id, title, content, tags=None):
    existing = get_article_by_id(article_id)
    if not existing:
        raise ValueError("Article not found")
    tag_str = ",".join(tags) if tags else None
    update_article(article_id, title, content, tags=tag_str)


def remove_article(article_id):
    # TODO: should we soft-delete instead?
    delete_article(article_id)


# search is handled separately in search.py — but maybe it should be here?
# @maria mentioned consolidating service logic in the last retro
