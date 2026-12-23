
from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form, Depends
from server.main_website.auth import admin_required
from server.core.database import main_db_sync
from server.main_website.models.team_models import Member, MemberHidden
from server.main_website.controllers.image import upload_image
import uuid

router = APIRouter(prefix="/team", tags=["Team"])

# CREATE member
@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_member(
    admin=Depends(admin_required),

    member_name: str = Form(...),
    member_roll_number: str = Form(...),
    member_designation: str = Form(...),
    member_tag: str = Form(""),
    member_about: str = Form(""),
    member_github_id: str = Form(None),
    member_linkedin: str = Form(None),
    member_email: str = Form(None),
    member_image: str = Form(None),

    image: UploadFile = File(None)
):

    image_url = member_image or ""

    if image is not None:
        image_url = upload_image(image)

    generated_id = str(uuid.uuid4())

    tags_list = [
        tag.strip()
        for tag in member_tag.split(",")
        if tag.strip()
    ]

    member = Member(
        member_id=generated_id,
        member_name=member_name,
        member_image=image_url,
        member_roll_number=member_roll_number,
        member_designation=member_designation,
        member_tag=tags_list,
        member_about=member_about,
        member_github_id=member_github_id,
        member_linkedin=member_linkedin,
        member_email=member_email
    )

    main_db_sync.team.insert_one(member.model_dump())

    return {
        "success": True,
        "message": "Member created",
        "member_id": generated_id
    }


# GET all members (public only)
@router.get("/")
def get_members():

    members = list(main_db_sync.team.find({}, {"_id": 0}))

    return {
        "success": True,
        "data": members,
        "message": "Members fetched"
    }


# GET admin member with hidden data
@router.get("/admin/{member_id}")
def get_member_admin(

    member_id: str,

    admin=Depends(admin_required)

):

    member = main_db_sync.team.find_one(
        {"member_id": member_id},
        {"_id": 0}
    )

    hidden = main_db_sync.team_hidden.find_one(
        {"member_id": member_id},
        {"_id": 0}
    )

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return {
        "success": True,
        "member": member,
        "hidden": hidden
    }


# GET single member (public)
@router.get("/{member_id}")
def get_member(member_id: str):

    member = main_db_sync.team.find_one(
        {"member_id": member_id},
        {"_id": 0}
    )

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return {
        "success": True,
        "data": member,
        "message": "Member fetched"
    }


# GET member WITH hidden data using code
@router.get("/{member_id}/{code}")
def get_member_with_hidden(member_id: str, code: str):

    member = main_db_sync.team.find_one(
        {"member_id": member_id},
        {"_id": 0}
    )

    hidden = main_db_sync.team_hidden.find_one(
        {"member_id": member_id},
        {"_id": 0}
    )

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    # Check code
    if not hidden or hidden.get("member_hidden_code") != code:

        return {
            "success": True,
            "member": member,
            "hidden": None,
            "message": "Invalid code, hidden data not accessible"
        }

    return {
        "success": True,
        "member": member,
        "hidden": hidden,
        "message": "Member full data fetched"
    }


# CREATE hidden data
@router.post("/hidden/{member_id}")
def create_hidden(

    member_id: str,
    hidden: MemberHidden,

    admin=Depends(admin_required)

):

    hidden_data = hidden.model_dump()
    hidden_data["member_id"] = member_id
    main_db_sync.team_hidden.insert_one(hidden_data)

    return {
        "success": True,
        "message": "Hidden data created"
    }

@router.post("/comment/{member_id}")
def add_comment(member_id: str, data: dict):

    main_db_sync.team_hidden.update_one(
        {"member_id": member_id},
        {
            "$push": {
                "member_hidden_comments": data["comment"]
            }
        }
    )

    return {
        "success": True
    }


@router.delete("/comment/{member_id}/{index}")
def delete_comment(
    member_id: str,
    index: int,
    admin=Depends(admin_required),
):

    hidden = main_db_sync.team_hidden.find_one(
        {"member_id": member_id}
    )

    if not hidden:
        raise HTTPException(
            status_code=404,
            detail="Hidden data not found"
        )

    comments = hidden.get("member_hidden_comments", [])

    if index < 0 or index >= len(comments):
        raise HTTPException(
            status_code=404,
            detail="Comment index invalid"
        )

    comments.pop(index)

    main_db_sync.team_hidden.update_one(
        {"member_id": member_id},
        {
            "$set": {
                "member_hidden_comments": comments
            }
        }
    )

    return {
        "success": True,
        "message": "Comment deleted"
    }


# UPDATE member
@router.put("/{member_id}")
async def update_member(

    member_id: str,

    admin=Depends(admin_required),

    member_name: str = Form(None),
    member_roll_number: str = Form(None),
    member_designation: str = Form(None),
    member_tag: str = Form(""),
    member_about: str = Form(""),
    member_github_id: str = Form(None),
    member_linkedin: str = Form(None),
    member_email: str = Form(None),
    member_image: str = Form(None),

    image: UploadFile = File(None)

):

    existing_member = main_db_sync.team.find_one(
        {"member_id": member_id},
        {"_id": 0}
    )

    if not existing_member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    update_data = {}

    if member_name is not None:
        update_data["member_name"] = member_name

    if member_roll_number is not None:
        update_data["member_roll_number"] = member_roll_number

    if member_designation is not None:
        update_data["member_designation"] = member_designation

    if member_tag is not None:
        update_data["member_tag"] = [
            tag.strip()
            for tag in member_tag.split(",")
            if tag.strip()
        ]

    if member_about is not None:
        update_data["member_about"] = member_about

    if member_github_id is not None:
        update_data["member_github_id"] = member_github_id

    if member_linkedin is not None:
        update_data["member_linkedin"] = member_linkedin

    if member_email is not None:
        update_data["member_email"] = member_email

    if member_image is not None:
        update_data["member_image"] = member_image

    # Upload new image if provided
    if image is not None:

        image_url = upload_image(image)

        update_data["member_image"] = image_url

    main_db_sync.team.update_one(
        {"member_id": member_id},
        {"$set": update_data}
    )

    updated_member = main_db_sync.team.find_one(
        {"member_id": member_id},
        {"_id": 0}
    )

    return {
        "success": True,
        "data": updated_member,
        "message": "Member updated"
    }


# CLEANUP empty records
@router.delete("/cleanup-empty")
def cleanup_empty():

    result = main_db_sync.team.delete_many({
        "$or": [
            {"member_id": ""},
            {"member_id": {"$exists": False}}
        ]
    })

    return {
        "deleted": result.deleted_count
    }


# DELETE member
@router.delete("/{member_id}")
def delete_member(

    member_id: str,

    admin=Depends(admin_required)

):

    result = main_db_sync.team.delete_one({"member_id": member_id})

    # Also delete hidden data
    main_db_sync.team_hidden.delete_one({"member_id": member_id})

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return {
        "success": True,
        "message": "Member deleted"
    }


# CREATE / UPDATE hidden data
@router.put("/hidden/{member_id}")
def save_hidden(

    member_id: str,
    hidden: MemberHidden,

    admin=Depends(admin_required)

):

    hidden_data = hidden.model_dump()
    hidden_data["member_id"] = member_id
    main_db_sync.team_hidden.update_one(
        {"member_id": member_id},
        {"$set": hidden_data},
        upsert=True
    )

    return {
        "success": True,
        "message": "Hidden data succesfully updated"
    }

