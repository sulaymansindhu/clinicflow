
from sqlmodel import SQLModel, create_engine, Session
import os
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./clinicflow.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)
def init_db():
    from ..models.entities import Clinic, PatientSession, SummaryDocument, Alert, IntakeAnswerSet, RiskAssessment, ChatTurn  # noqa
    SQLModel.metadata.create_all(engine)
def get_session():
    return Session(engine)
