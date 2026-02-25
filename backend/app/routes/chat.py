
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
from ..services.db import engine
from sqlmodel import Session, select
from ..models.entities import ChatTurn, PatientSession, SummaryDocument, RiskAssessment, IntakeAnswerSet, Alert, Clinic
from ..services.llm import chat_reply, generate_summary, detect_intent
from ..services.redflags import assess_risk_from_text
from ..services.bus import manager
import uuid, json

router = APIRouter()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    clinic_slug: str = "demo"
    chat_session_id: str | None = None
    messages: List[ChatMessage]

@router.post('/message')
def message(req: ChatRequest):
    chat_id = req.chat_session_id or str(uuid.uuid4())
    with Session(engine) as s:
        for m in req.messages:
            s.add(ChatTurn(chat_session_id=chat_id, role=m.role, content=m.content))
        rows = s.exec(select(ChatTurn).where(ChatTurn.chat_session_id == chat_id).order_by(ChatTurn.created_at)).all()
        history = [{"role": r.role, "content": r.content} for r in rows]
        reply = chat_reply(history)
        s.add(ChatTurn(chat_session_id=chat_id, role='assistant', content=reply)); s.commit()
    return {"chat_session_id": chat_id, "reply": reply}

class FinaliseRequest(BaseModel):
    clinic_slug: str
    chat_session_id: str
    patient_name: str
    dob: str
    mobile: str

@router.post('/finalise')
async def finalise(req: FinaliseRequest):
    with Session(engine) as s:
        clinic = s.exec(select(Clinic).where(Clinic.slug==req.clinic_slug)).first()
        if not clinic: return {'ok': False, 'error': 'clinic not found'}
        rows = s.exec(select(ChatTurn).where(ChatTurn.chat_session_id == req.chat_session_id).order_by(ChatTurn.created_at)).all()
        transcript = "\n".join([f"{r.role}: {r.content}" for r in rows])
        intent = detect_intent(transcript)
        risk_level, reasons = assess_risk_from_text(transcript)
        class P: pass
        payload = P(); payload.patient_name = req.patient_name; payload.dob = req.dob; payload.mobile = req.mobile; payload.reason = intent + ' (chat)'
        html, json_doc = generate_summary(payload, risk_level, reasons)
        ps = PatientSession(clinic_id=clinic.id, patient_name=req.patient_name, dob=req.dob, mobile=req.mobile, reason=payload.reason)
        s.add(ps); s.commit(); s.refresh(ps)
        s.add(IntakeAnswerSet(session_id=ps.id, answers_json=json.dumps({'transcript': transcript}))); s.commit()
        s.add(RiskAssessment(session_id=ps.id, level=risk_level, reasons=json.dumps(reasons))); s.commit()
        s.add(SummaryDocument(session_id=ps.id, html=html, json=json.dumps(json_doc), delivered_via='manual')); s.commit()
        if risk_level.lower()=='red':
            s.add(Alert(clinic_id=clinic.id, session_id=ps.id, level='red', message='Red flag in chat intake.')); s.commit()
        await manager.broadcast({'type':'patient_added','id': ps.id, 'name': ps.patient_name, 'reason': ps.reason, 'risk': risk_level})
        return {'ok': True, 'session_id': ps.id, 'risk': risk_level}
