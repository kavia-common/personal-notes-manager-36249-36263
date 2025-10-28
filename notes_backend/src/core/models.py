from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Note:
    """Domain model for a note entity stored in JSON persistence."""
    id: int
    title: str
    content: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def update(self, title: Optional[str] = None, content: Optional[str] = None) -> None:
        """Update mutable fields and bump updated_at timestamp."""
        if title is not None:
            self.title = title
        if content is not None:
            self.content = content
        self.updated_at = datetime.utcnow()
