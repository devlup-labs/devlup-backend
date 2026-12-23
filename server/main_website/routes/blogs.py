from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form, Depends
from server.main_website.auth import admin_required
from server.core.database import main_db_sync
from server.main_website.models.blog_models import Blog
from server.main_website.controllers.image import upload_image
import uuid

router = APIRouter(prefix="/blogs", tags=["Blogs"])


# CREATE blog
@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_blog(

    blog_title: str = Form(...),
    blog_subtitle: str = Form(None),
    blog_tags: str = Form(...),

    blog_author: str = Form(...),
    blog_date: str = Form(...),

    blog_author_instagram: str = Form(None),
    blog_author_github: str = Form(None),
    blog_author_linkedin: str = Form(None),

    blog_content: str = Form(None),

    thumbnail: UploadFile = File(...)

):
    thumbnail_url = upload_image(thumbnail)

    generated_id = str(uuid.uuid4())

    tags_list = [
        tag.strip()
        for tag in blog_tags.split(",")
        if tag.strip()
    ]

    blog = Blog(
        blog_id=generated_id,
        blog_title=blog_title,
        blog_subtitle=blog_subtitle,
        blog_tags=tags_list,
        blog_thumbnail=thumbnail_url,
        blog_author=blog_author,
        blog_date=blog_date,
        blog_author_instagram=blog_author_instagram,
        blog_author_github=blog_author_github,
        blog_author_linkedin=blog_author_linkedin,
        blog_content=blog_content,
    )

    main_db_sync.blogs.insert_one(blog.model_dump())

    return {
        "success": True,
        "message": "Blog created",
        "blog_id": generated_id
    }


# GET all blogs (preview only)
@router.get("/")
def get_blogs():

    blogs = list(
        main_db_sync.blogs.find(
            {},
            {
                "_id": 0,
                "blog_content": 0,
            }
        )
    )

    return {
        "success": True,
        "data": blogs,
        "message": "Blogs fetched"
    }


# UPLOAD inline blog content image (Cloudinary)
@router.post("/upload-image")
async def upload_blog_image(
    image: UploadFile = File(...),
    admin=Depends(admin_required),
):
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    image_url = upload_image(image)
    return {"success": True, "url": image_url}


# GET single blog
@router.get("/{blog_id}")
def get_blog(blog_id: str):

    blog = main_db_sync.blogs.find_one(
        {"blog_id": blog_id},
        {"_id": 0}
    )

    if not blog:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    return {
        "success": True,
        "data": blog,
        "message": "Blog fetched"
    }


# UPDATE blog
@router.put("/{blog_id}")
async def update_blog(

    blog_id: str,

    blog_title: str = Form(None),
    blog_subtitle: str = Form(None),
    blog_tags: str = Form(None),

    blog_author: str = Form(None),
    blog_date: str = Form(None),

    blog_author_instagram: str = Form(None),
    blog_author_github: str = Form(None),
    blog_author_linkedin: str = Form(None),

    blog_content: str = Form(None),

    thumbnail: UploadFile = File(None)

):

    existing_blog = main_db_sync.blogs.find_one(
        {"blog_id": blog_id},
        {"_id": 0}
    )

    if not existing_blog:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    update_data = {}

    if blog_title is not None:
        update_data["blog_title"] = blog_title

    if blog_subtitle is not None:
        update_data["blog_subtitle"] = blog_subtitle

    if blog_tags is not None:

        update_data["blog_tags"] = [
            tag.strip()
            for tag in blog_tags.split(",")
            if tag.strip()
        ]

    if blog_author is not None:
        update_data["blog_author"] = blog_author

    if blog_date is not None:
        update_data["blog_date"] = blog_date

    if blog_author_instagram is not None:
        update_data["blog_author_instagram"] = blog_author_instagram

    if blog_author_github is not None:
        update_data["blog_author_github"] = blog_author_github

    if blog_author_linkedin is not None:
        update_data["blog_author_linkedin"] = blog_author_linkedin

    if blog_content is not None:
        update_data["blog_content"] = blog_content

    if thumbnail is not None:

        thumbnail_url = upload_image(thumbnail)

        update_data["blog_thumbnail"] = thumbnail_url

    main_db_sync.blogs.update_one(
        {"blog_id": blog_id},
        {"$set": update_data}
    )

    updated_blog = main_db_sync.blogs.find_one(
        {"blog_id": blog_id},
        {"_id": 0}
    )

    return {
        "success": True,
        "data": updated_blog,
        "message": "Blog updated"
    }


# DELETE blog
@router.delete("/{blog_id}")
def delete_blog(blog_id: str):

    result = main_db_sync.blogs.delete_one(
        {"blog_id": blog_id}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    return {
        "success": True,
        "message": "Blog deleted"
    }