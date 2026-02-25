
from fastapi import APIRouter, Query
from pydantic import BaseModel
from ..services.db import engine
from sqlmodel import Session, select
from ..models.entities import PatientSession, RiskAssessment, SummaryDocument, Clinic
from ..services.bus import manager
import json

router = APIRouter()

@router.get('/waiting')
def waiting_list(clinic: str = Query(default="demo")):
    with Session(engine) as s:
        c = s.exec(select(Clinic).where(Clinic.slug==clinic)).first()
        if not c: return {'patients': []}
        rows = s.exec(select(PatientSession).where(PatientSession.clinic_id==c.id).order_by(PatientSession.created_at.desc())).all()
        resp = []
        for r in rows:
            risk = s.exec(select(RiskAssessment).where(RiskAssessment.session_id==r.id)).first()
            resp.append({
                'id': r.id, 'name': r.patient_name, 'reason': r.reason,
                'status': r.status, 'risk': (risk.level if risk else 'unknown')
            })
        return {'patients': resp}

class StatusChange(BaseModel):
    status: str  # waiting | in_room | done

@router.post('/session/{sid}/status')
async def update_status(sid: int, body: StatusChange):
    with Session(engine) as s:
        ps = s.get(PatientSession, sid)
        if not ps: return {'ok': False}
        ps.status = body.status; s.add(ps); s.commit()
    await manager.broadcast({'type':'status_change','id': sid, 'status': body.status})
    return {'ok': True}

@router.get('/session/{sid}/summary')
def get_summary(sid: int):
    with Session(engine) as s:
        row = s.exec(select(SummaryDocument).where(SummaryDocument.session_id==sid)).first()
        if not row: return {'ok': False}
        try:
            j = json.loads(row.json)
        except Exception:
            j = {'soap': '', 'risk': {}}
        return {'ok': True, 'html': row.html, 'soap': j.get('soap') or '', 'json': j}
