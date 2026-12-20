from fastapi import APIRouter, Depends, HTTPException
from server.main_website.auth import admin_required
from server.core.database import main_user_collection
from bson import ObjectId

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/dashboard")
def dashboard(user = Depends(admin_required)):
    return {"message": "Welcome Admin"}