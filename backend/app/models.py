from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum, JSON, UniqueConstraint
from sqlalchemy.orm import relationship
import enum
from .database import Base


class PostStatus(str, enum.Enum):
    draft = "draft"
    scheduled = "scheduled"
    posted = "posted"
    failed = "failed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=True)
    name = Column(String(255), nullable=True)
    linkedin_profile_url = Column(String(500), nullable=True)
    headline = Column(String(500), nullable=True)
    summary = Column(Text, nullable=True)
    industry = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    skills = Column(JSON, nullable=True)
    brand_voice = Column(Text, nullable=True)
    language = Column(String(10), default="en")
    linkedin_member_urn = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tokens = relationship("OAuthToken", back_populates="user", cascade="all, delete-orphan")
    posts = relationship("Post", back_populates="user", cascade="all, delete-orphan")
    ideas = relationship("ContentIdea", back_populates="user", cascade="all, delete-orphan")


class OAuthToken(Base):
    __tablename__ = "oauth_tokens"
    __table_args__ = (
        UniqueConstraint("user_id", "provider", name="uq_user_provider"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    provider = Column(String(50), nullable=False)  # e.g., 'linkedin'
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    scope = Column(String(500), nullable=True)

    user = relationship("User", back_populates="tokens")


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content_text = Column(Text, nullable=False)
    content_html = Column(Text, nullable=True)
    media_url = Column(String(1000), nullable=True)
    hashtags = Column(JSON, nullable=True)
    language = Column(String(10), default="en")

    scheduled_for = Column(DateTime, nullable=True)
    posted_at = Column(DateTime, nullable=True)
    linkedin_urn = Column(String(255), nullable=True)
    status = Column(Enum(PostStatus), default=PostStatus.draft, nullable=False)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="posts")
    metrics = relationship("EngagementMetric", back_populates="post", cascade="all, delete-orphan")


class EngagementMetric(Base):
    __tablename__ = "engagement_metrics"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    impressions = Column(Integer, default=0)
    collected_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("Post", back_populates="metrics")


class ContentIdea(Base):
    __tablename__ = "content_ideas"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    tags = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="ideas")