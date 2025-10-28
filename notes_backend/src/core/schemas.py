from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NoteBase(BaseModel):
    """Base fields for Note representations."""
    title: str = Field(..., description="Title of the note", min_length=1, max_length=200)
    content: str = Field(..., description="Content/body of the note", min_length=1)


# PUBLIC_INTERFACE
class NoteCreate(NoteBase):
    """Request schema for creating a new note."""
    pass


# PUBLIC_INTERFACE
class NoteUpdate(BaseModel):
    """Request schema for updating an existing note."""
    title: Optional[str] = Field(None, description="Updated title of the note", min_length=1, max_length=200)
    content: Optional[str] = Field(None, description="Updated content/body of the note", min_length=1)

    def model_validate_non_empty(self) -> None:
        """Ensure at least one field is provided for update."""
        if self.title is None and self.content is None:
            raise ValueError("At least one of 'title' or 'content' must be provided.")


# PUBLIC_INTERFACE
class NoteRead(NoteBase):
    """Response schema for reading a note."""
    id: int = Field(..., description="Unique identifier of the note")
    created_at: datetime = Field(..., description="Creation timestamp in UTC")
    updated_at: datetime = Field(..., description="Last update timestamp in UTC")

    class Config:
        from_attributes = True
