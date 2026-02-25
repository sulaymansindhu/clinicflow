
from fastapi import APIRouter
from sqlmodel import Session, select
from ..services.db import engine
from ..models.entities import PatientSession, SummaryDocument, Clinic
import json, datetime

router = APIRouter()

def payload_common(ps: PatientSession, sd: SummaryDocument):
    j = {}
    try:
        j = json.loads(sd.json)
    except Exception:
        pass
    return {
        "patient": {"name": ps.patient_name, "dob": ps.dob, "mobile": ps.mobile},
        "visit": {"reason": ps.reason, "datetime": ps.created_at.isoformat()},
        "summary": j.get("soap") or j.get("summary") or "",
        "risk": j.get("risk", {}),
        "meta": {"session_id": ps.id}
    }

@router.get("/bestpractice/{sid}")
def best_practice_export(sid: int):
    with Session(engine) as s:
        ps = s.get(PatientSession, sid)
        if not ps: return {"ok":False}
        sd = s.exec(select(SummaryDocument).where(SummaryDocument.session_id==sid)).first()
        if not sd: return {"ok":False}
        base = payload_common(ps, sd)
        # Mock mapping to BP "ClinicalNotes" style payload
        return {"ok": True, "format":"BestPractice", "payload": {
            "Patient": base["patient"],
            "Encounter": {"DateTime": base["visit"]["datetime"], "Reason": base["visit"]["reason"]},
            "Notes": base["summary"],
            "Risk": base["risk"]
        }}

@router.get("/medicaldirector/{sid}")
def medical_director_export(sid: int):
    with Session(engine) as s:
        ps = s.get(PatientSession, sid)
        if not ps: return {"ok":False}
        sd = s.exec(select(SummaryDocument).where(SummaryDocument.session_id==sid)).first()
        if not sd: return {"ok":False}
        base = payload_common(ps, sd)
        # Mock mapping to MD "ProgressNote" style payload
        return {"ok": True, "format":"MedicalDirector", "payload": {
            "Demographics": base["patient"],
            "ProgressNote": {"CreatedAt": base["visit"]["datetime"], "Subject": base["visit"]["reason"], "Body": base["summary"]},
            "Risk": base["risk"]
        }}
