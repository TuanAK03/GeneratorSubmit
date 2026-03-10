from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional

# Schema cho request
class FormCreateRequest(BaseModel):
    form_url: str

# Schema cho response
class FormToolResponse(BaseModel):
    id: int
    form_url: str
    form_id: str
    form_title: Optional[str] = None
    form_description: Optional[str] = None
    total_questions: int = 0
    created_at: datetime
    is_active: bool = True
    
    class Config:
        from_attributes = True

# Schema cho update
class FormUpdateRequest(BaseModel):
    form_title: Optional[str] = None
    form_description: Optional[str] = None
    is_active: Optional[bool] = None

# Schema cho parsed form data
class ParsedFormData(BaseModel):
    form_id: str
    form_title: Optional[str] = None
    form_description: Optional[str] = None
    total_questions: int = 0
    metadata: Optional[dict] = None

# Schema cho bulk submit request
class BulkSubmitRequest(BaseModel):
    form_url: str
    count: int = 10  # Số lần submit (mặc định 10)
    delay: float = 1.0  # Delay giữa các request (giây)
