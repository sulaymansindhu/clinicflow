
from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime

class Clinic(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    slug: str
    api_key: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PatientSession(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    clinic_id: int = Field(foreign_key="clinic.id")
    patient_name: str
    dob: str
    mobile: str
    reason: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "waiting"  # waiting | in_room | done

class IntakeAnswerSet(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="patientsession.id")
    answers_json: str

class RiskAssessment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="patientsession.id")
    level: str
    reasons: str

class SummaryDocument(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="patientsession.id")
    html: str
    json: str
    delivered_via: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Alert(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    clinic_id: int = Field(foreign_key="clinic.id")
    session_id: int
    level: str
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ChatTurn(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chat_session_id: str
    role: str
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
