from typing import List, Optional

from .models import Note
from .schemas import NoteCreate, NoteUpdate
from .storage import JSONNoteStorage


class NotesRepository:
    """Repository layer providing synchronous CRUD operations."""

    def __init__(self, storage: Optional[JSONNoteStorage] = None) -> None:
        self.storage = storage or JSONNoteStorage()

    # PUBLIC_INTERFACE
    def list(self, q: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Note]:
        """List notes with optional text search and pagination."""
        notes = self.storage.list_notes()
        if q:
            q_lower = q.lower()
            notes = [n for n in notes if q_lower in n.title.lower() or q_lower in n.content.lower()]
        # Deterministic order: newest first by created_at then id
        notes.sort(key=lambda n: (n.created_at, n.id), reverse=True)
        return notes[offset: offset + limit]

    # PUBLIC_INTERFACE
    def get(self, note_id: int) -> Optional[Note]:
        """Get a note by ID."""
        return self.storage.get_note(note_id)

    # PUBLIC_INTERFACE
    def create(self, payload: NoteCreate) -> Note:
        """Create a new note."""
        note = Note(id=0, title=payload.title, content=payload.content)
        return self.storage.add_note(note)

    # PUBLIC_INTERFACE
    def update(self, note_id: int, payload: NoteUpdate) -> Optional[Note]:
        """Update an existing note by ID."""
        existing = self.storage.get_note(note_id)
        if not existing:
            return None
        # Validate at least one field present
        payload.model_validate_non_empty()
        existing.update(title=payload.title, content=payload.content)
        return self.storage.update_note(existing)

    # PUBLIC_INTERFACE
    def delete(self, note_id: int) -> bool:
        """Delete a note by ID."""
        return self.storage.delete_note(note_id)
