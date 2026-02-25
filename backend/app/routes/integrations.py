
from fastapi import APIRouter
from pydantic import BaseModel
from ..services.db import engine
from sqlmodel import Session, select
from ..models.entities import PatientSession, IntakeAnswerSet, RiskAssessment, SummaryDocument, Clinic
from ..services.redflags import assess_risk_from_text
from ..services.llm import generate_summary
from ..services.bus import manager
import json

router = APIRouter()

class ExternalCheckin(BaseModel):
    provider: str  # 'hotdoc' | 'heidi'
    clinic_slug: str
    patient_name: str
    dob: str
    mobile: str
    reason: str

@router.post("/hotdoc/checkin")
@router.post("/heidi/checkin")
async def ext_checkin(body: ExternalCheckin):
    with Session(engine) as s:
        clinic = s.exec(select(Clinic).where(Clinic.slug==body.clinic_slug)).first()
        if not clinic: return {'ok': False, 'error': 'clinic not found'}
        ps = PatientSession(clinic_id=clinic.id, patient_name=body.patient_name, dob=body.dob, mobile=body.mobile, reason=body.reason)
        s.add(ps); s.commit(); s.refresh(ps)
        s.add(IntakeAnswerSet(session_id=ps.id, answers_json=json.dumps({"provider": body.provider}))); s.commit()
        # auto summary from reason
        class P: pass
        p = P(); p.patient_name=body.patient_name; p.dob=body.dob; p.mobile=body.mobile; p.reason=body.reason
        risk, reasons = assess_risk_from_text(body.reason)
        html, j = generate_summary(p, risk, reasons)
        s.add(SummaryDocument(session_id=ps.id, html=html, json=json.dumps(j), delivered_via=body.provider)); s.commit()
        await manager.broadcast({'type':'patient_added','id': ps.id, 'name': ps.patient_name, 'reason': ps.reason, 'risk': risk})
        return {'ok': True, 'session_id': ps.id, 'risk': risk}
