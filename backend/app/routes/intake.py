
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Any, Dict
from ..services.db import engine
from sqlmodel import Session, select
from ..models.entities import PatientSession, IntakeAnswerSet, RiskAssessment, SummaryDocument, Alert, Clinic
from ..services.redflags import assess_risk
from ..services.llm import generate_summary
from ..services.bus import manager
import json

router = APIRouter()

class IntakePayload(BaseModel):
    clinic_slug: str
    patient_name: str
    dob: str
    mobile: str
    reason: str
    answers: Dict[str, Any]

@router.post('/submit')
async def submit_intake(payload: IntakePayload):
    with Session(engine) as session:
        clinic = session.exec(select(Clinic).where(Clinic.slug==payload.clinic_slug)).first()
        if not clinic: return {'ok': False, 'error':'clinic not found'}
        ps = PatientSession(clinic_id=clinic.id, patient_name=payload.patient_name, dob=payload.dob, mobile=payload.mobile, reason=payload.reason)
        session.add(ps); session.commit(); session.refresh(ps)
        session.add(IntakeAnswerSet(session_id=ps.id, answers_json=json.dumps(payload.answers))); session.commit()
        risk_level, reasons = assess_risk(payload.reason, payload.answers)
        session.add(RiskAssessment(session_id=ps.id, level=risk_level, reasons=json.dumps(reasons))); session.commit()
        html, json_doc = generate_summary(payload, risk_level, reasons)
        session.add(SummaryDocument(session_id=ps.id, html=html, json=json.dumps(json_doc), delivered_via='manual')); session.commit()
        if risk_level.lower() == 'red':
            session.add(Alert(clinic_id=clinic.id, session_id=ps.id, level='red', message='Red flag intake received.')); session.commit()
        await manager.broadcast({'type':'patient_added','id': ps.id, 'name': ps.patient_name, 'reason': ps.reason, 'risk': risk_level})
        return {'ok': True, 'session_id': ps.id, 'risk': risk_level}
