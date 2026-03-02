"""
社交媒体发布服务

负责：
- Twitter OAuth 2.0 认证
- Tweet 发布
- LinkedIn OAuth 和发布
- Token 管理
"""

from typing import Optional
from app.config import settings


class SocialService:
    """社交媒体发布服务"""

    # Twitter OAuth 2.0 配置
    TWITTER_CLIENT_ID = settings.TWITTER_API_KEY
    TWITTER_CLIENT_SECRET = settings.TWITTER_API_SECRET
    TWITTER_REDIRECT_URI = f"{settings.FRONTEND_URL}/auth/twitter/callback"
    TWITTER_API_BASE = "https://api.twitter.com/2"

    # LinkedIn OAuth 配置
    LINKEDIN_CLIENT_ID = settings.LINKEDIN_CLIENT_ID
    LINKEDIN_CLIENT_SECRET = settings.LINKEDIN_CLIENT_SECRET
    LINKEDIN_REDIRECT_URI = f"{settings.FRONTEND_URL}/auth/linkedin/callback"

    def get_twitter_oauth_url(self, state: str) -> str:
        """获取 Twitter OAuth 2.0 授权 URL"""
        import urllib.parse

        params = {
            "response_type": "code",
            "client_id": self.TWITTER_CLIENT_ID,
            "redirect_uri": self.TWITTER_REDIRECT_URI,
            "scope": "tweet.read tweet.write users.read",
            "state": state,
            "code_challenge": "challenge",
            "code_challenge_method": "plain"
        }
        auth_url = f"{self.TWITTER_API_BASE}/oauth2/authorize?{urllib.parse.urlencode(params)}"
        return auth_url

    async def exchange_twitter_code_for_token(
        self,
        code: str,
        code_verifier: str
    ) -> dict:
        """用 authorization code 换取 Twitter access token"""
        import httpx

        params = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.TWITTER_REDIRECT_URI,
            "client_id": self.TWITTER_CLIENT_ID,
            "code_verifier": code_verifier,
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.TWITTER_API_BASE}/oauth2/token",
                data=params,
                headers=headers
            )
            response.raise_for_status()
            return response.json()

    async def post_tweet(
        self,
        access_token: str,
        content: str
    ) -> dict:
        """发布 Tweet"""
        import httpx

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        data = {
            "text": content
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.TWITTER_API_BASE}/2/tweets",
                headers=headers,
                json=data
            )
            response.raise_for_status()
            return response.json()

    def get_linkedin_oauth_url(self, state: str) -> str:
        """获取 LinkedIn OAuth 授权 URL"""
        import urllib.parse

        params = {
            "response_type": "code",
            "client_id": self.LINKEDIN_CLIENT_ID,
            "redirect_uri": self.LINKEDIN_REDIRECT_URI,
            "scope": "w_member_social",
            "state": state
        }
        auth_url = f"https://www.linkedin.com/oauth/v2/authorization?{urllib.parse.urlencode(params)}"
        return auth_url

    async def exchange_linkedin_code_for_token(
        self,
        code: str
    ) -> dict:
        """用 authorization code 换取 LinkedIn access token"""
        import httpx

        params = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.LINKEDIN_REDIRECT_URI,
            "client_id": self.LINKEDIN_CLIENT_ID,
            "client_secret": self.LINKEDIN_CLIENT_SECRET,
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://www.linkedin.com/oauth/v2/accessToken",
                data=params,
                headers=headers
            )
            response.raise_for_status()
            return response.json()

    async def post_to_linkedin(
        self,
        access_token: str,
        content: str,
        owner_urn: str = "urn:li:person:123"
    ) -> dict:
        """发布到 LinkedIn UGC Post"""
        import httpx

        headers = {
            "Authorization": f"Bearer {access_token}",
            "X-Restli-Protocol-Version": "2.0.0",
            "Content-Type": "application/json",
        }

        # LinkedIn UGC Post 格式
        data = {
            "author": owner_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": content
                    },
                    "shareMediaCategory": "NONE"
                }
            }
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.linkedin.com/v2/ugcPosts",
                headers=headers,
                json=data
            )
            response.raise_for_status()
            return response.json()
