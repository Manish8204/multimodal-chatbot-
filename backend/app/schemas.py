from uuid import UUID
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class MessageRequest(BaseModel):
    message: str = Field(min_length=1,max_length=8000)
    session_id: UUID
    image_url: Optional[str] = Field(default=None,max_length=2800000)

    @field_validator("message")
    @classmethod
    def check_text(cls,s):
        if not s.strip():
            raise ValueError("Enter a question")
        return s.strip()

    @field_validator("image_url")
    @classmethod
    def check_image(cls,s):
        if s and not s.startswith(("data:image/png;base64,","data:image/jpeg;base64,","data:image/webp;base64,")):
            raise ValueError("Upload a JPEG, WebP or PNG file")
        return s

class MessageResponse(BaseModel):
    role: str
    content: str
    image_url: Optional[str] = None
    created_at: datetime

class HealthResponse(BaseModel):
    status: str
    message: str
