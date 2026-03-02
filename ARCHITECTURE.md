# DevGrow - 系统架构文档

## 技术栈

### 后端
- **框架**: Python 3.11+ (FastAPI 0.104+)
- **数据库**: PostgreSQL 15+
- **AI 服务**: OpenAI GPT-4 API
- **任务队列**: Celery + Redis (可选，MVP 可简化)

### 前端
- **框架**: React 18+ + TypeScript 5+
- **样式**: Tailwind CSS 3.4+
- **状态管理**: React Query (TanStack Query)
- **构建工具**: Vite

### 部署
- **平台**: Railway / Vercel
- **容器**: Docker
- **CI/CD**: GitHub Actions

---

## 系统架构

```
┌─────────────────────────────────────────────────┐
│              GitHub                            │
│         (Webhook Server)                     │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌──────────────────────────────────────────────────┐
│          Nginx / Load Balancer             │
└─────────────┬────────────────────────┬─────────┘
              │                    │
              ▼                    ▼
┌─────────────────────┐  ┌──────────────────┐
│   FastAPI App     │  │   PostgreSQL    │
│                   │  │                 │
│  /webhook/github  │  │  - users       │
│  /api/auth        │  │  - repositories│
│  /api/generate    │  │  - posts       │
│  /api/publish     │  │  - social_accs  │
│  /api/dashboard    │  └──────────────────┘
│                   │
│  ┌─────────────┐  │
│  │  Services   │  │
│  │  - webhook  │  │
│  │  - ai       │──┼────────────────┐
│  │  - social   │  │             │
│  └─────────────┘  │             ▼
└───────────────────┘  ┌──────────────────┐
                       │  OpenAI GPT-4  │
                       │                  │
                       └──────────────────┘
              │
              ▼
┌──────────────────────────────────────────┐
│      Social Platform APIs              │
│  - Twitter (X) API v2              │
│  - LinkedIn Marketing API              │
└──────────────────────────────────────────┘
              ▲
              │
┌──────────────────────────────────────────┐
│      React Frontend                  │
│  - Dashboard                        │
│  - Repo Config                      │
│  - Post Preview                     │
│  - OAuth Flows                      │
└──────────────────────────────────────────┘
```

---

## API 接口设计

### 1. GitHub Webhook

**POST** `/api/v1/webhook/github`

接收 GitHub 事件。

**请求体**:
```json
{
  "event_type": "push|pull_request|release",
  "repository": {
    "id": 123,
    "name": "devgrow",
    "full_name": "zc9083/devgrow",
    "owner": {
      "login": "zc9083"
    }
  },
  "sender": {
    "id": 456,
    "login": "zc9083"
  },
  "payload": {
    // GitHub 完整事件数据
  }
}
```

**响应**: `202 Accepted`

---

### 2. AI 内容生成

**POST** `/api/v1/ai/generate`

生成营销文案。

**请求体**:
```json
{
  "event_type": "pr_merged|release|push",
  "github_data": {
    "title": "feat: add dark mode",
    "description": "Add dark mode support...",
    "commits": ["commit messages..."],
    "files_changed": ["file1.js", "file2.js"]
  },
  "templates": {
    "tweet": "自定义模板",
    "linkedin": "自定义模板"
  }
}
```

**响应**:
```json
{
  "tweet": "🚀 Just shipped dark mode! Check it out: https://github.com/zc9083/devgrow",
  "linkedin": "Excited to announce dark mode in DevGrow! 🚀\n\nKey highlights:\n- Dark mode support\n- Performance improvements\n\nTry it now: https://github.com/zc9083/devgrow",
  "changelog": "## Dark Mode Release\n\n- Dark mode support\n- Performance improvements"
}
```

---

### 3. 社交媒体发布

**POST** `/api/v1/social/publish`

发布到社交平台。

**请求体**:
```json
{
  "platform": "twitter|linkedin",
  "content": "post content",
  "user_id": 123
}
```

**响应**:
```json
{
  "status": "success|failed",
  "post_id": "platform_post_id",
  "url": "https://twitter.com/user/status/12345",
  "published_at": "2026-03-02T14:00:00Z"
}
```

---

### 4. Dashboard 数据

**GET** `/api/v1/dashboard`

获取用户数据。

**响应**:
```json
{
  "user": {
    "id": 123,
    "github_id": "123456",
    "email": "zc9083@163.com"
  },
  "repositories": [
    {
      "id": 1,
      "repo_name": "devgrow",
      "webhook_enabled": true,
      "last_event": "2026-03-02T14:00:00Z"
    }
  ],
  "recent_posts": [
    {
      "id": 1,
      "event_type": "pr_merged",
      "generated_content": {...},
      "status": "published",
      "published_at": "2026-03-02T14:00:00Z"
    }
  ],
  "stats": {
    "total_posts": 50,
    "twitter_posts": 30,
    "linkedin_posts": 20,
    "this_month_posts": 12
  }
}
```

---

## 数据库设计

### 核心表

#### users
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    github_id VARCHAR(255) UNIQUE NOT NULL,
    github_username VARCHAR(255),
    email VARCHAR(255),
    display_name VARCHAR(255),
    avatar_url TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_users_github_id ON users(github_id);
```

#### repositories
```sql
CREATE TABLE repositories (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    github_repo_id INTEGER UNIQUE NOT NULL,
    repo_name VARCHAR(255) NOT NULL,
    repo_full_name VARCHAR(255) NOT NULL,
    webhook_secret VARCHAR(255) NOT NULL,
    webhook_enabled BOOLEAN DEFAULT true,
    auto_publish_twitter BOOLEAN DEFAULT false,
    auto_publish_linkedin BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_repositories_user_id ON repositories(user_id);
CREATE INDEX idx_repositories_github_id ON repositories(github_repo_id);
```

#### social_accounts
```sql
CREATE TABLE social_accounts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    platform VARCHAR(50) NOT NULL, -- 'twitter', 'linkedin'
    platform_user_id VARCHAR(255),
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    token_expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, platform)
);

CREATE INDEX idx_social_accounts_user_id ON social_accounts(user_id);
CREATE INDEX idx_social_accounts_platform ON social_accounts(platform);
```

#### generated_posts
```sql
CREATE TABLE generated_posts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    repository_id INTEGER REFERENCES repositories(id) ON DELETE CASCADE,
    github_event_type VARCHAR(50) NOT NULL, -- 'push', 'pull_request', 'release'
    github_event_data JSONB NOT NULL,
    generated_content JSONB NOT NULL,
    status VARCHAR(50) DEFAULT 'draft', -- 'draft', 'generated', 'published', 'failed'
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_generated_posts_user_id ON generated_posts(user_id);
CREATE INDEX idx_generated_posts_repository_id ON generated_posts(repository_id);
CREATE INDEX idx_generated_posts_status ON generated_posts(status);
CREATE INDEX idx_generated_posts_created_at ON generated_posts(created_at DESC);
```

#### publish_history
```sql
CREATE TABLE publish_history (
    id SERIAL PRIMARY KEY,
    post_id INTEGER REFERENCES generated_posts(id) ON DELETE CASCADE,
    platform VARCHAR(50) NOT NULL, -- 'twitter', 'linkedin'
    platform_post_id VARCHAR(255),
    status VARCHAR(50) NOT NULL, -- 'success', 'failed', 'pending'
    error_message TEXT,
    response_data JSONB,
    published_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_publish_history_post_id ON publish_history(post_id);
CREATE INDEX idx_publish_history_platform ON publish_history(platform);
CREATE INDEX idx_publish_history_status ON publish_history(status);
```

---

## 项目结构

```
devgrow/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI 入口
│   │   ├── config.py               # 配置管理
│   │   ├── database.py             # 数据库连接
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── webhooks.py      # GitHub webhook 处理
│   │   │   │   ├── auth.py          # OAuth 认证
│   │   │   │   ├── posts.py         # 帖子生成和查询
│   │   │   │   └── social.py        # 社媒发布
│   │   │   └── deps.py          # 依赖注入
│   │   │
│   │   ├── models/                # SQLAlchemy 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── repository.py
│   │   │   ├── social_account.py
│   │   │   ├── post.py
│   │   │   └── publish_history.py
│   │   │
│   │   ├── schemas/               # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── repository.py
│   │   │   ├── post.py
│   │   │   └── social.py
│   │   │
│   │   └── services/              # 业务逻辑
│   │       ├── __init__.py
│   │       ├── ai_service.py       # AI 内容生成
│   │       ├── github_service.py   # GitHub API 调用
│   │       └── social_service.py   # 社媒发布
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_webhooks.py
│   │   ├── test_ai.py
│   │   └── test_social.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── main.tsx               # React 入口
│   │   ├── App.tsx                # 根组件
│   │   ├── components/
│   │   │   ├── Layout.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── RepoConfig.tsx
│   │   │   ├── PostPreview.tsx
│   │   │   └── OAuthButton.tsx
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Settings.tsx
│   │   │   └── History.tsx
│   │   ├── api/
│   │   │   └── client.ts          # API 调用
│   │   └── lib/
│   │       └── utils.ts
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   └── vite.config.ts
│
├── docker-compose.yml               # 本地开发环境
├── .env.example                   # 环境变量模板
├── .gitignore
├── README.md
└── ARCHITECTURE.md
```

---

## 环境变量

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/devgrow

# GitHub
GITHUB_WEBHOOK_SECRET=your_webhook_secret
GITHUB_APP_ID=your_github_app_id
GITHUB_APP_SECRET=your_github_app_secret

# AI
OPENAI_API_KEY=sk-...

# Social Platforms
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
LINKEDIN_CLIENT_ID=your_linkedin_client_id
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret

# Frontend
FRONTEND_URL=http://localhost:5173
BACKEND_URL=http://localhost:8000
```

---

## 安全考虑

### 1. GitHub Webhook 验证
- 验证 `X-Hub-Signature` header
- 使用 HMAC-SHA256 验证 payload
- 防止伪造 webhook 请求

### 2. OAuth 流程
- 使用 state 参数防止 CSRF
- 安全存储 access token
- 定期刷新过期的 token

### 3. API 认证
- JWT token 认证
- token 有效期管理
- token 刷新机制

### 4. 速率限制
- API 请求速率限制
- 防止滥用

### 5. 敏感数据
- token 加密存储
- 环境变量管理
- 不在日志中输出敏感信息

---

## MVP 功能范围

### Phase 1 (Week 1-2)
- [ ] GitHub Webhook 接收
- [ ] 用户认证（GitHub OAuth）
- [ ] 数据库模型和迁移
- [ ] AI 内容生成（基本）
- [ ] Twitter OAuth 和发布

### Phase 2 (Week 3)
- [ ] LinkedIn OAuth 和发布
- [ ] 前端 Dashboard（基础）
- [ ] 仓库配置页面
- [ ] 内容预览和编辑

### Phase 3 (Week 4)
- [ ] 测试和 bug 修复
- [ ] 部署到生产环境
- [ ] 文档和用户指南
- [ ] 用户测试和反馈收集

---

## 下一步

1. 初始化后端项目结构
2. 设置数据库和模型
3. 实现 GitHub Webhook 处理
4. 集成 OpenAI API
5. 实现前端 Dashboard

---

*文档版本：v1.0*
*最后更新：2026-03-02*
