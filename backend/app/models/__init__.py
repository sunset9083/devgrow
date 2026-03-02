from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    github_id = Column(String(255), unique=True, nullable=False)
    github_username = Column(String(255))
    email = Column(String(255))
    display_name = Column(String(255))
    avatar_url = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    repositories = relationship("Repository", back_populates="user", cascade="all, delete-orphan")
    social_accounts = relationship("SocialAccount", back_populates="user", cascade="all, delete-orphan")


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    github_repo_id = Column(Integer, unique=True, nullable=False)
    repo_name = Column(String(255), nullable=False)
    repo_full_name = Column(String(255), nullable=False)
    webhook_secret = Column(String(255), nullable=False)
    webhook_enabled = Column(Boolean, default=True)
    auto_publish_twitter = Column(Boolean, default=False)
    auto_publish_linkedin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="repositories")
    posts = relationship("GeneratedPost", back_populates="repository", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_repositories_user_id', 'user_id'),
        Index('idx_repositories_github_id', 'github_repo_id'),
    )


class SocialAccount(Base):
    __tablename__ = "social_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(50), nullable=False)  # 'twitter', 'linkedin'
    platform_user_id = Column(String(255))
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text)
    token_expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="social_accounts")

    __table_args__ = (
        Index('idx_social_accounts_user_id', 'user_id'),
        Index('idx_social_accounts_platform', 'platform'),
        Index('idx_social_accounts_user_platform_unique', 'user_id', 'platform', unique=True),
    )


class GeneratedPost(Base):
    __tablename__ = "generated_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False, index=True)
    github_event_type = Column(String(50), nullable=False)  # 'push', 'pull_request', 'release'
    github_event_data = Column(JSON, nullable=False)
    generated_content = Column(JSON, nullable=False)
    status = Column(String(50), default='draft')  # 'draft', 'generated', 'published', 'failed'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    repository = relationship("Repository", back_populates="posts")
    publish_history = relationship("PublishHistory", back_populates="post", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_generated_posts_user_id', 'user_id'),
        Index('idx_generated_posts_repository_id', 'repository_id'),
        Index('idx_generated_posts_status', 'status'),
        Index('idx_generated_posts_created_at', 'created_at'),
    )


class PublishHistory(Base):
    __tablename__ = "publish_history"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("generated_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(50), nullable=False)  # 'twitter', 'linkedin'
    platform_post_id = Column(String(255))
    status = Column(String(50), nullable=False)  # 'success', 'failed', 'pending'
    error_message = Column(Text)
    response_data = Column(JSON)
    published_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    post = relationship("GeneratedPost", back_populates="publish_history")

    __table_args__ = (
        Index('idx_publish_history_post_id', 'post_id'),
        Index('idx_publish_history_platform', 'platform'),
        Index('idx_publish_history_status', 'status'),
    )
