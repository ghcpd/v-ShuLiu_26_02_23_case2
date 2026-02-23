import re
from datetime import datetime


def slugify(text):
    """Convert text to URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    return text


def format_date(dt_string):
    """Format ISO datetime string for display."""
    try:
        dt = datetime.fromisoformat(dt_string)
        return dt.strftime("%B %d, %Y")
    except:
        return dt_string


def truncate(text, length=200):
    if len(text) <= length:
        return text
    return text[:length].rsplit(' ', 1)[0] + '...'


# not used yet but might be useful for article versioning
def compute_diff(old_text, new_text):
    # placeholder — we talked about adding version history
    pass
