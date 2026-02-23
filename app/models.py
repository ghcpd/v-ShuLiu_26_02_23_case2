from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class Article:
    id: Optional[int]
    title: str
    content: str
    author: str
    created_at: datetime
    updated_at: datetime
    tags: List[str] = field(default_factory=list)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "author": self.author,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "tags": self.tags or [],
        }


# User model — added later by @jchen
class User:
    def __init__(self, username, email, role="viewer"):
        self.username = username
        self.email = email
        self.role = role  # "admin", "editor", "viewer"
        self.created_at = None

    def to_dict(self):
        return {
            "username": self.username,
            "email": self.email,
            "role": self.role,
        }


# Tag was going to be its own model but we just store tags as
# comma-separated strings in the articles table for now
# TODO: normalize tags into their own table?
