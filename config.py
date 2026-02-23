import os

# Central configuration — not all modules use this yet
# Some files still read os.environ directly

DATABASE_PATH = os.environ.get("TEAMWIKI_DB_PATH", "./wiki.db")
SECRET_KEY = os.environ.get("TEAMWIKI_SECRET", "dev-secret-key-change-me")
SERVER_PORT = int(os.environ.get("TEAMWIKI_PORT", 5000))
DEBUG_MODE = os.environ.get("TEAMWIKI_DEBUG", "true").lower() == "true"

# Elasticsearch (not in use yet)
ES_HOST = os.environ.get("ES_HOST", "localhost:9200")
ES_ENABLED = os.environ.get("ES_ENABLED", "false").lower() == "true"
