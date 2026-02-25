
from fastapi import APIRouter
from pydantic import BaseModel
from ..services.db import engine
from sqlmodel import Session, select
from ..models.entities import Clinic
router = APIRouter()
class LoginBody(BaseModel):
    clinic_slug: str
    api_key: str
@router.post('/login')
def login(body: LoginBody):
    with Session(engine) as s:
        c = s.exec(select(Clinic).where(Clinic.slug==body.clinic_slug)).first()
        if not c or c.api_key != body.api_key:
            return {'ok': False}
        # return a pseudo token (use real JWT in prod)
        return {'ok': True, 'token': body.api_key, 'clinic': {'name': c.name, 'slug': c.slug}}
