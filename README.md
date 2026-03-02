# DevGrow - GitHub 自动营销工具

通过 GitHub 代码自动生成营销文案并发布到多平台。

## 功能特性

- 🔄 **GitHub Webhook 集成** - 自动监听 PR、Release、Push 事件
- 🤖 **AI 内容生成** - 自动生成 Tweet、LinkedIn Post、Changelog
- 📱 **多平台发布** - 一键发布到 Twitter、LinkedIn
- 🎨 **可视化 Dashboard** - 配置、预览、编辑、历史管理

## 快速开始

### 前置要求

- Python 3.11+
- PostgreSQL 15+
- Node.js 18+
- Docker & Docker Compose

### 1. 克隆仓库

```bash
git clone https://github.com/zc9083/devgrow.git
cd devgrow
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API keys
```

### 3. 使用 Docker 启动

```bash
docker-compose up -d
```

这将启动：
- PostgreSQL (端口 5432)
- FastAPI Backend (端口 8000)
- React Frontend (端口 5173)

### 4. 访问应用

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 开发

### 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

## 配置 GitHub Webhook

1. 登录 GitHub
2. 进入你的仓库设置 → Webhooks
3. 添加新的 webhook：
   - Payload URL: `http://your-domain.com/api/v1/webhooks/github`
   - Content type: `application/json`
   - Secret: 你在 `.env` 中配置的 `GITHUB_WEBHOOK_SECRET`
   - 事件选择：
     - Push
     - Pull requests
     - Releases

## API 文档

访问 http://localhost:8000/docs 查看 Swagger API 文档。

## 项目结构

```
devgrow/
├── backend/              # Python FastAPI 后端
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── api/        # API 路由
│   │   ├── models/      # SQLAlchemy 模型
│   │   ├── schemas/     # Pydantic schemas
│   │   └── services/    # 业务逻辑
│   ├── tests/         # 测试
│   └── requirements.txt
├── frontend/            # React 前端
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── api/
│   │   └── lib/
│   └── package.json
├── docker-compose.yml  # Docker 配置
└── .env.example       # 环境变量模板
```

## 路线图

### MVP (Phase 1)
- [x] 系统架构设计
- [x] 数据库模型
- [ ] GitHub Webhook 处理
- [ ] AI 内容生成集成
- [ ] Twitter OAuth 和发布
- [ ] 前端 Dashboard（基础）

### Phase 2
- [ ] LinkedIn OAuth 和发布
- [ ] 模板自定义
- [ ] 邮件通知
- [ ] 数据分析和报告

### Phase 3
- [ ] Product Hunt 自动化
- [ ] Hacker News 投放优化
- [ ] 团队协作功能
- [ ] API 访问

## 技术栈

- **后端**: Python 3.11, FastAPI, PostgreSQL
- **前端**: React 18, TypeScript, Tailwind CSS
- **AI**: OpenAI GPT-4
- **部署**: Docker, Railway

## 许可证

MIT

## 联系

- 作者: zc9083
- GitHub: https://github.com/zc9083/devgrow

---

*© 2026 DevGrow. All rights reserved.*
