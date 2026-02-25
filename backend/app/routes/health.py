from fastapi import APIRouter
router=APIRouter()
@router.get('/health')
def h(): return {'ok': True}
