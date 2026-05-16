from typing import List, Literal, Optional

from pydantic import BaseModel, Field

Gender = Literal["male", "female", "unknown"]
SeatPosition = Literal["driver", "passenger", "rear"]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(..., min_length=8, max_length=64)
    gender: Gender = "unknown"
    seat_position: SeatPosition = "driver"
    model: Optional[str] = Field(None, max_length=128, description="硅基流动模型 ID")
    history: List[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    model: str = ""
    lead_prompt: bool = False
    extracted_lead: Optional["LeadRecord"] = None


class LeadCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    phone: str = Field(..., min_length=11, max_length=11)
    gender: Gender = "unknown"
    seat_position: SeatPosition = "driver"
    session_id: Optional[str] = None
    note: Optional[str] = None


class LeadRecord(BaseModel):
    id: str
    name: str
    phone: str
    gender: Gender
    seat_position: SeatPosition
    session_id: Optional[str] = None
    note: Optional[str] = None
    created_at: str


class LeadsListResponse(BaseModel):
    items: List[LeadRecord]
    total: int


class LeadsExportResponse(BaseModel):
    filename: str
    content: str
    count: int
