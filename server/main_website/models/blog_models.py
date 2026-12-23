from pydantic import BaseModel
from typing import List, Optional


class BlogPreview(BaseModel):
    blog_id: Optional[str] = None
    blog_title: str
    blog_subtitle: Optional[str] = None
    blog_tags: List[str]
    blog_thumbnail: str
    blog_author: str
    blog_date: str
    blog_author_instagram: Optional[str] = None
    blog_author_github: Optional[str] = None
    blog_author_linkedin: Optional[str] = None


class Blog(BlogPreview):
    blog_content: Optional[str] = None


class Comment(BaseModel):
    comment_id: Optional[str] = None
    blog_id: str
    comment_text: str
    created_at: Optional[str] = None