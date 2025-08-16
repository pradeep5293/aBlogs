from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from .models import PostStatus


class UserBase(BaseModel):
    email: Optional[str] = None
    name: Optional[str] = None
    linkedin_profile_url: Optional[str] = None
    headline: Optional[str] = None
    summary: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    skills: Optional[List[str]] = None
    brand_voice: Optional[str] = None
    language: Optional[str] = "en"


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class OAuthToken(BaseModel):
    id: int
    provider: str
    scope: Optional[str] = None
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ContentIdeaBase(BaseModel):
    title: str
    description: Optional[str] = None
    tags: Optional[List[str]] = None


class ContentIdeaCreate(ContentIdeaBase):
    pass


class ContentIdea(ContentIdeaBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class PostBase(BaseModel):
    content_text: str
    content_html: Optional[str] = None
    media_url: Optional[str] = None
    hashtags: Optional[List[str]] = None
    language: Optional[str] = "en"


class PostCreate(PostBase):
    scheduled_for: Optional[datetime] = None


class PostUpdate(BaseModel):
    content_text: Optional[str] = None
    content_html: Optional[str] = None
    media_url: Optional[str] = None
    hashtags: Optional[List[str]] = None
    language: Optional[str] = None
    scheduled_for: Optional[datetime] = None
    status: Optional[PostStatus] = None


class Post(PostBase):
    id: int
    user_id: int
    scheduled_for: Optional[datetime] = None
    posted_at: Optional[datetime] = None
    linkedin_urn: Optional[str] = None
    status: PostStatus
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EngagementMetric(BaseModel):
    id: int
    post_id: int
    likes: int
    comments: int
    shares: int
    impressions: int
    collected_at: datetime

    class Config:
        from_attributes = True


class GenerateContentRequest(BaseModel):
    topic: str = Field(..., description="Topic or seed for content generation")
    format_type: str = Field("text", description="text|carousel|article|poll")
    tone: str = Field("professional", description="Tone of voice")
    call_to_action: Optional[str] = None
    hashtags: Optional[List[str]] = None
    language: Optional[str] = "en"


class GenerateContentResponse(BaseModel):
    content_text: str
    hashtags: List[str]
    title: Optional[str] = None
    outline: Optional[List[str]] = None