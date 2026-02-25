
from fastapi import APIRouter, Header
from ..services.db import engine
from sqlmodel import Session, select
from ..models.entities import Clinic
router = APIRouter()
@router.post('/bootstrap')
def bootstrap():
    with Session(engine) as s:
        existing = s.exec(select(Clinic)).first()
        if not existing:
            s.add(Clinic(name='Demo Clinic', slug='demo', api_key='demo-key')); s.commit()
            return {'created': True}
    return {'created': False}
@router.post('/clinic')
def create_clinic(name:str, slug:str, api_key:str, x_api_key: str | None = Header(default=None)):
    # global simple gate: require any existing clinic's api_key to create more
    with Session(engine) as s:
        chk = s.exec(select(Clinic).where(Clinic.api_key == (x_api_key or ''))).first()
        if not chk: return {'ok': False, 'error': 'unauthorized'}
        s.add(Clinic(name=name, slug=slug, api_key=api_key)); s.commit()
        return {'ok': True}
