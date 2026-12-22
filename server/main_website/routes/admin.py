from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Form
from bson import ObjectId
from server.main_website.auth import admin_required
from server.core.database import main_user_collection
from server.core.security import verify_password, hash_password

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard")
def dashboard(user=Depends(admin_required)):
    return {"message": "Welcome Admin"}


@router.put("/change-password")
async def change_credentials(
    current_password: str = Form(...),
    new_password: Optional[str] = Form(None),
    new_email: Optional[str] = Form(None),
    user=Depends(admin_required),
):
    if not new_password and not new_email:
        raise HTTPException(
            status_code=400,
            detail="Provide new_password or new_email",
        )

    user_id = ObjectId(user["id"])
    admin_doc = await main_user_collection.find_one({"_id": user_id})

    if not admin_doc:
        raise HTTPException(status_code=404, detail="Admin not found")

    if not verify_password(current_password, admin_doc["password"]):
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    update_fields = {}

    if new_password:
        update_fields["password"] = hash_password(new_password)

    if new_email:
        existing = await main_user_collection.find_one(
            {"email": new_email, "_id": {"$ne": user_id}}
        )
        if existing:
            raise HTTPException(status_code=400, detail="Email already in use")
        update_fields["email"] = new_email

    await main_user_collection.update_one({"_id": user_id}, {"$set": update_fields})

    return {"message": "Admin credentials updated successfully"}