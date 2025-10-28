import json
import os
import tempfile
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .models import Note


class JSONNoteStorage:
    """Simple JSON file storage for notes with atomic writes.

    File structure:
    {
        "last_id": <int>,
        "notes": [ {...}, ... ]
    }
    """

    def __init__(self, data_dir: Optional[Path] = None, filename: str = "notes.json") -> None:
        self.base_dir = data_dir or Path(__file__).resolve().parents[2] / "data"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.file_path = self.base_dir / filename
        if not self.file_path.exists():
            self._initialize_file()

    def _initialize_file(self) -> None:
        payload = {"last_id": 0, "notes": []}
        self._atomic_write(payload)

    def _atomic_write(self, payload: Dict) -> None:
        """Atomically write JSON payload to disk."""
        tmp_fd, tmp_path = tempfile.mkstemp(dir=str(self.base_dir), prefix=".notes.", suffix=".json")
        try:
            with os.fdopen(tmp_fd, "w", encoding="utf-8") as tmp_file:
                json.dump(payload, tmp_file, indent=2, default=self._json_default)
                tmp_file.flush()
                os.fsync(tmp_file.fileno())
            os.replace(tmp_path, self.file_path)
        finally:
            # Best-effort cleanup if replace failed before
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    @staticmethod
    def _json_default(o):
        if isinstance(o, datetime):
            return o.isoformat()
        return o

    def _read_all(self) -> Dict:
        if not self.file_path.exists():
            self._initialize_file()
        with self.file_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _deserialize_note(self, data: Dict) -> Note:
        return Note(
            id=int(data["id"]),
            title=data["title"],
            content=data["content"],
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
        )

    # PUBLIC_INTERFACE
    def list_notes(self) -> List[Note]:
        """Return all notes from storage."""
        data = self._read_all()
        return [self._deserialize_note(d) for d in data.get("notes", [])]

    # PUBLIC_INTERFACE
    def get_note(self, note_id: int) -> Optional[Note]:
        """Return a single note by ID, or None if not found."""
        data = self._read_all()
        for raw in data.get("notes", []):
            if int(raw["id"]) == note_id:
                return self._deserialize_note(raw)
        return None

    # PUBLIC_INTERFACE
    def add_note(self, note: Note) -> Note:
        """Persist a new note and return it with assigned ID."""
        data = self._read_all()
        last_id = int(data.get("last_id", 0)) + 1
        note.id = last_id
        data["last_id"] = last_id
        notes = data.get("notes", [])
        notes.append(self._serialize_note(note))
        data["notes"] = notes
        self._atomic_write(data)
        return note

    # PUBLIC_INTERFACE
    def update_note(self, note: Note) -> Optional[Note]:
        """Update an existing note. Returns updated note or None if not found."""
        data = self._read_all()
        notes = data.get("notes", [])
        for idx, raw in enumerate(notes):
            if int(raw["id"]) == note.id:
                notes[idx] = self._serialize_note(note)
                data["notes"] = notes
                self._atomic_write(data)
                return note
        return None

    # PUBLIC_INTERFACE
    def delete_note(self, note_id: int) -> bool:
        """Delete a note by ID. Returns True if deleted, False if not found."""
        data = self._read_all()
        notes = data.get("notes", [])
        new_notes = [n for n in notes if int(n["id"]) != note_id]
        if len(new_notes) == len(notes):
            return False
        data["notes"] = new_notes
        self._atomic_write(data)
        return True

    def _serialize_note(self, note: Note) -> Dict:
        data = asdict(note)
        data["created_at"] = note.created_at.isoformat()
        data["updated_at"] = note.updated_at.isoformat()
        return data
