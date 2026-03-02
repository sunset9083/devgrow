from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    github_id: str
    email: Optional[str]
    display_name: Optional[str]
    avatar_url: Optional[str]

class UserResponse(BaseModel):
    id: int
    github_id: str
    github_username: Optional[str]
    email: Optional[str]
    display_name: Optional[str]
    avatar_url: Optional[str]

class RepositoryCreate(BaseModel):
    repo_name: str
    repo_full_name: str
    webhook_secret: str
    auto_publish_twitter: bool = False
    auto_publish_linkedin: bool = False

class RepositoryResponse(BaseModel):
    id: int
    repo_name: str
    repo_full_name: str
    webhook_enabled: bool
    auto_publish_twitter: bool
    auto_publish_linkedin: bool

class AIContentRequest(BaseModel):
    event_type: str  # 'pr_merged', 'release', 'push'
    github_data: dict
    templates: Optional[dict]

class AIContentResponse(BaseModel):
    tweet: Optional[str]
    linkedin: Optional[str]
    changelog: Optional[str]

class SocialPublishRequest(BaseModel):
    platform: str  # 'twitter', 'linkedin'
    content: str
    user_id: int
