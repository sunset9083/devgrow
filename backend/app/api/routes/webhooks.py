from fastapi import APIRouter, Request, HTTPException, Header, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Repository, GeneratedPost, PublishHistory
from app.config import settings
import hmac
import hashlib

router = APIRouter()

@router.post("/github", status_code=202)
async def github_webhook(
    request: Request,
    x_hub_signature: str = Header(None, alias="X-Hub-Signature-256"),
    db: Session = Depends(get_db)
):
    """
    接收 GitHub webhook 事件
    """
    # Read payload
    payload = await request.body()
    payload_text = await request.body()

    # Verify webhook signature
    if x_hub_signature:
        signature = "sha256=" + hmac.new(
            settings.GITHUB_WEBHOOK_SECRET.encode(),
            payload_text,
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(signature, x_hub_signature):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid signature"
            )

    # Parse event type
    event_type = request.headers.get("X-GitHub-Event")

    # Handle different event types
    if event_type == "push":
        await handle_push_event(payload, db)
    elif event_type == "pull_request":
        await handle_pull_request_event(payload, db)
    elif event_type == "release":
        await handle_release_event(payload, db)
    else:
        print(f"Received unsupported event type: {event_type}")

    return {"status": "accepted", "event": event_type}


async def handle_push_event(payload: dict, db: Session):
    """
    处理 push 事件
    """
    # 解析 payload
    repo_data = payload.get("repository", {})
    sender_data = payload.get("sender", {})
    commits = payload.get("commits", [])

    print(f"Push event: {len(commits)} commits to {repo_data.get('full_name')}")

    # TODO: 存储到数据库
    # TODO: 触发 AI 内容生成


async def handle_pull_request_event(payload: dict, db: Session):
    """
    处理 pull_request 事件
    """
    action = payload.get("action")
    pr_data = payload.get("pull_request", {})

    # 只处理 merged 的 PR
    if action == "closed" and pr_data.get("merged"):
        print(f"PR merged: {pr_data.get('title')}")

        # TODO: 存储到数据库
        # TODO: 触发 AI 内容生成 Tweet、LinkedIn post


async def handle_release_event(payload: dict, db: Session):
    """
    处理 release 事件
    """
    release_data = payload.get("release", {})
    repo_data = payload.get("repository", {})

    print(f"Release event: {release_data.get('tag_name')}")

    # TODO: 存储到数据库
    # TODO: 触发 AI 内容生成（Tweet、LinkedIn、Changelog）
