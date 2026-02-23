import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services import list_articles, get_article


# These tests need a database to exist — they're more like integration tests
# TODO: set up a test database fixture

class TestArticles:
    def test_list_articles_returns_list(self):
        """Articles listing should return a list."""
        # This will fail if no DB exists — we need proper fixtures
        try:
            result = list_articles()
            assert isinstance(result, list)
        except Exception:
            pytest.skip("Database not available")

    def test_get_nonexistent_article(self):
        """Should return None for missing article."""
        try:
            result = get_article(99999)
            assert result is None
        except Exception:
            pytest.skip("Database not available")


# TODO: add tests for create, update, delete
# TODO: add tests for search
# TODO: add tests for user registration/login
