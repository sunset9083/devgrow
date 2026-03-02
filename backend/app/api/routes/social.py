"""
API 端点：AI 内容生成和社交媒体发布
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.services.ai_service import AIService
from app.services.social_service import SocialService

router = APIRouter()

# 初始化服务
ai_service = AIService()
social_service = SocialService()


# Request/Response Models
class GenerateContentRequest(BaseModel):
    event_type: str  # 'pr_merged', 'release', 'push'
    github_data: dict
    templates: Optional[dict] = None


class GenerateContentResponse(BaseModel):
    tweet: Optional[str]
    linkedin: Optional[str]
    changelog: Optional[str]


@router.post("/generate", response_model=GenerateContentResponse)
async def generate_content(
    request: GenerateContentRequest,
    db: Session = Depends(get_db)
):
    """
    生成营销文案

    根据 GitHub 事件生成 Tweet、LinkedIn Post 和 Changelog
    """
    try:
        # 调用 AI 服务生成内容
        content = await ai_service.generate_content(
            event_type=request.event_type,
            github_data=request.github_data,
            templates=request.templates
        )
        return GenerateContentResponse(**content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Content generation failed: {str(e)}")


@router.get("/oauth/twitter")
async def get_twitter_oauth():
    """
    获取 Twitter OAuth 2.0 授权 URL
    """
    import secrets

    # 生成随机 state 用于 CSRF 保护
    state = secrets.token_urlsafe(32)

    auth_url = social_service.get_twitter_oauth_url(state)
    return {"auth_url": auth_url, "state": state}


@router.post("/oauth/twitter/callback")
async def twitter_oauth_callback(
    code: str,
    state: str,
    code_verifier: str
):
    """
    Twitter OAuth 2.0 回调
    """
    try:
        # 换取 access token
        token_response = await social_service.exchange_twitter_code_for_token(
            code=code,
            code_verifier=code_verifier
        )

        # TODO: 存储到数据库
        # TODO: 返回 JWT 给前端

        return {
            "status": "success",
            "access_token": token_response.get("access_token")
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Twitter OAuth failed: {str(e)}")


@router.get("/oauth/linkedin")
async def get_linkedin_oauth():
    """
    获取 LinkedIn OAuth 授权 URL
    """
    import secrets

    # 生成随机 state
    state = secrets.token_urlsafe(32)

    auth_url = social_service.get_linkedin_oauth_url(state)
    return {"auth_url": auth_url, "state": state}


@router.post("/oauth/linkedin/callback")
async def linkedin_oauth_callback(
    code: str,
    state: str
):
    """
    LinkedIn OAuth 回调
    """
    try:
        # 换取 access token
        token_response = await social_service.exchange_linkedin_code_for_token(code=code)

        # TODO: 存储到数据库
        # TODO: 返回 JWT 给前端

        return {
            "status": "success",
            "access_token": token_response.get("access_token")
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"LinkedIn OAuth failed: {str(e)}")


@router.post("/publish/twitter")
async def publish_to_twitter(
    access_token: str,
    content: str
):
    """
    发布 Tweet
    """
    try:
        result = await social_service.post_tweet(
            access_token=access_token,
            content=content
        )
        return {
            "status": "success",
            "tweet_id": result.get("data", {}).get("id")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to publish tweet: {str(e)}")


@router.post("/publish/linkedin")
async def publish_to_linkedin(
    access_token: str,
    content: str
):
    """
    发布到 LinkedIn
    """
    try:
        result = await social_service.post_to_linkedin(
            access_token=access_token,
            content=content
        )
        return {
            "status": "success",
            "post_id": result.get("id")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to publish to LinkedIn: {str(e)}")
