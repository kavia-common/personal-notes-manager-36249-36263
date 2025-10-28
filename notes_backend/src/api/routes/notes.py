from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status, Query

# Adjust imports to be relative to the 'api' package (two levels up from routes):
# src/
#   api/
#     routes/
#       notes.py   -> needs to import from src/core -> two dots up to 'api', three to root
# The correct relative path from api/routes to core is '..' (to api) then '..' (to src) then 'core' is at same level as api.
# However, Python package relative import counts only packages. Here, 'api' and 'core' are sibling packages under 'src'.
# So we should go up two levels to 'src' and then down to 'core'.
from ..core.repository import NotesRepository  # type: ignore
from ..core.schemas import NoteCreate, NoteRead, NoteUpdate  # type: ignore

router = APIRouter()


def get_repository() -> NotesRepository:
    # In a larger app, dependency injection could be expanded
    return NotesRepository()


# PUBLIC_INTERFACE
@router.get(
    "",
    response_model=List[NoteRead],
    summary="List notes",
    description="Retrieve a paginated list of notes with optional full-text query on title and content.",
    responses={
        200: {"description": "List of notes"},
    },
)
def list_notes(
    q: Optional[str] = Query(default=None, description="Full-text query across title and content"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of notes to return"),
    offset: int = Query(0, ge=0, description="Number of notes to skip for pagination"),
    repo: NotesRepository = Depends(get_repository),
):
    """List notes with optional query, limit and offset."""
    return repo.list(q=q, limit=limit, offset=offset)


# PUBLIC_INTERFACE
@router.post(
    "",
    response_model=NoteRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create note",
    description="Create a new note and return the created resource.",
    responses={
        201: {"description": "Note created"},
        400: {"description": "Invalid input"},
    },
)
def create_note(
    payload: NoteCreate,
    response: Response,
    repo: NotesRepository = Depends(get_repository),
):
    """Create a note and set Location header."""
    note = repo.create(payload)
    response.headers["Location"] = f"/notes/{note.id}"
    return note


# PUBLIC_INTERFACE
@router.get(
    "/{note_id}",
    response_model=NoteRead,
    summary="Get note by ID",
    description="Retrieve a single note by its ID.",
    responses={
        200: {"description": "Note found"},
        404: {"description": "Note not found"},
    },
)
def get_note(
    note_id: int,
    repo: NotesRepository = Depends(get_repository),
):
    """Get a single note or 404 if missing."""
    note = repo.get(note_id)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note


# PUBLIC_INTERFACE
@router.put(
    "/{note_id}",
    response_model=NoteRead,
    summary="Update note",
    description="Update an existing note by ID and return the updated resource.",
    responses={
        200: {"description": "Note updated"},
        400: {"description": "Invalid input"},
        404: {"description": "Note not found"},
    },
)
def update_note(
    note_id: int,
    payload: NoteUpdate,
    repo: NotesRepository = Depends(get_repository),
):
    """Update a note or return 404 if missing."""
    try:
        note = repo.update(note_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note


# PUBLIC_INTERFACE
@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete note",
    description="Delete a note by ID and return 204 on success.",
    responses={
        204: {"description": "Note deleted"},
        404: {"description": "Note not found"},
    },
)
def delete_note(
    note_id: int,
    repo: NotesRepository = Depends(get_repository),
):
    """Delete a note by ID."""
    ok = repo.delete(note_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
