from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: str
    image_url: Optional[str] = None
    thread_id: str