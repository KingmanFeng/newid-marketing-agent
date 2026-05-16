from typing import Literal, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.models.schemas import LeadCreate, LeadRecord, LeadsExportResponse, LeadsListResponse
from app.store.session_leads import capture_lead_from_message
from app.store.leads_store import (
    add_lead,
    delete_lead,
    export_csv,
    get_field_values,
    list_leads,
)

router = APIRouter(prefix="/api/v1/leads", tags=["leads"])

ViewType = Literal["all", "name", "phone", "gender"]


class LeadCaptureRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(..., min_length=8, max_length=64)
    gender: Literal["male", "female", "unknown"] = "unknown"
    seat_position: Literal["driver", "passenger", "rear"] = "driver"
    name: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=20)


class LeadCaptureResponse(BaseModel):
    saved: bool
    record: Optional[LeadRecord] = None


@router.post("/capture", response_model=LeadCaptureResponse)
def capture_lead(req: LeadCaptureRequest) -> LeadCaptureResponse:
    """从对话文本或表单字段捕获留资并落库。"""
    record = None
    if req.name and req.phone:
        phone = "".join(c for c in req.phone if c.isdigit())
        if len(phone) != 11:
            raise HTTPException(status_code=400, detail="手机号须为11位数字")
        record = add_lead(
            LeadCreate(
                name=req.name.strip(),
                phone=phone,
                gender=req.gender,
                seat_position=req.seat_position,
                session_id=req.session_id,
                note="对话/表单提交",
            )
        )
    else:
        text = req.message
        if req.phone:
            digits = "".join(c for c in req.phone if c.isdigit())
            if digits:
                text = f"{text} {digits}"
        if req.name:
            text = f"我叫{req.name.strip()} {text}"
        record = capture_lead_from_message(
            text, req.session_id, req.gender, req.seat_position
        )
    return LeadCaptureResponse(saved=record is not None, record=record)


@router.get("", response_model=LeadsListResponse)
def get_leads(view: ViewType = "all") -> LeadsListResponse:
    if view in ("name", "phone", "gender"):
        values = get_field_values(view)
        items = [
            LeadRecord(
                id=f"{view}-{i}",
                name=v if view == "name" else "",
                phone=v if view == "phone" else "",
                gender=v if view == "gender" else "unknown",  # type: ignore
                seat_position="driver",
                created_at="",
            )
            for i, v in enumerate(values)
        ]
        return LeadsListResponse(items=items, total=len(items))

    items = list_leads("all")
    return LeadsListResponse(items=items, total=len(items))


@router.post("", response_model=LeadRecord)
def create_lead(payload: LeadCreate) -> LeadRecord:
    if not payload.phone.isdigit() or len(payload.phone) != 11:
        raise HTTPException(status_code=400, detail="手机号须为11位数字")
    return add_lead(payload)


@router.delete("/{lead_id}")
def remove_lead(lead_id: str) -> dict:
    if not delete_lead(lead_id):
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"ok": True}


@router.get("/export")
def export_leads(view: ViewType = "all", download: bool = True):
    filename, content, count = export_csv(view)
    if download:
        return Response(
            content=content.encode("utf-8-sig"),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    return LeadsExportResponse(filename=filename, content=content, count=count)
