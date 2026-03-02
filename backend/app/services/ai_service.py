"""
AI 内容生成服务

负责：
- 调用 OpenAI GPT-4 API
- 根据 GitHub 事件生成营销文案
- 支持自定义模板
"""

import openai
from app.config import settings
from typing import Optional, Dict


class AIService:
    """AI 内容生成服务"""

    def __init__(self):
        """初始化 OpenAI 客户端"""
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4-turbo-preview"  # 使用 GPT-4 Turbo，更便宜

    async def generate_content(
        self,
        event_type: str,
        github_data: dict,
        templates: Optional[Dict] = None
    ) -> Dict[str, str]:
        """
        根据 GitHub 事件生成营销文案

        Args:
            event_type: 事件类型 ('pr_merged', 'release', 'push')
            github_data: GitHub 事件数据
            templates: 自定义模板（可选）

        Returns:
            {
                'tweet': '推文内容',
                'linkedin': 'LinkedIn 文章内容',
                'changelog': 'Changelog 内容'
            }
        """
        # 构建 prompt
        prompt = self._build_prompt(event_type, github_data, templates)

        try:
            # 调用 OpenAI API
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "你是一个资深的产品营销专家，专门帮助开发者推广他们的产品。"
                            "你的任务是根据 GitHub 事件自动生成营销文案。"
                            "\n"
                            "重要规则："
                            "1. 简洁有力，不要废话"
                            "2. 使用开发者习惯的术语（PR, commit, release, feature, bug fix）"
                            "3. 使用 emoji 增加吸引力，但不要过度"
                            "4. Tweet 必须在 280 字符以内"
                            "5. LinkedIn 文章要专业但有活力"
                            "6. 突出用户价值，而不是功能列表"
                            "7. 添加相关 hashtag（2-3 个）"
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,  # 稍微创造性
                max_tokens=1000
            )

            # 解析响应
            content = response.choices[0].message.content

            # 解析为结构化格式
            return self._parse_response(content)

        except Exception as e:
            print(f"AI 生成失败: {e}")
            raise

    def _build_prompt(
        self,
        event_type: str,
        github_data: dict,
        templates: Optional[Dict] = None
    ) -> str:
        """构建发送给 AI 的 prompt"""

        # 提取关键信息
        if event_type == "pr_merged":
            pr_title = github_data.get("title", "")
            pr_body = github_data.get("body", "")
            repo_name = github_data.get("repository", {}).get("full_name", "")

            return f"""
请为以下 GitHub PR merged 事件生成营销文案：

PR 标题：{pr_title}
PR 描述：{pr_body}
仓库：{repo_name}

请生成以下内容：

1. **Tweet** (280 字符以内):
   - 以 🚀 或其他 emoji 开头
   - 突出功能价值
   - 包含仓库链接

2. **LinkedIn 文章**:
   - 专业但活力
   - 3-4 段落
   - 以问题开头
   - 突出解决的问题

3. **简短更新描述**:
   - 1-2 句话
   - 适合邮件或社区公告

格式要求：
请以 JSON 格式返回，不要添加任何解释：
```json
{{
  "tweet": "...",
  "linkedin": "...",
  "changelog": "..."
}}
```

        elif event_type == "release":
            tag_name = github_data.get("tag_name", "")
            release_notes = github_data.get("body", "")
            repo_name = github_data.get("repository", {}).get("full_name", "")

            return f"""
请为以下 GitHub Release 事件生成营销文案：

版本标签：{tag_name}
Release Notes：{release_notes}
仓库：{repo_name}

请生成以下内容：

1. **Tweet** (280 字符以内):
   - 以 🎉 开头
   - 突出主要特性
   - 包含仓库链接

2. **LinkedIn 文章**:
   - 专业但活力
   - 列出关键特性（3-5 个）
   - 以 Excited to announce 开头

3. **完整 Changelog**:
   - Markdown 格式
   - 分组列出特性、改进、Bug 修复
   - 每个特性 1-2 句话描述

格式要求：
请以 JSON 格式返回：
```json
{{
  "tweet": "...",
  "linkedin": "...",
  "changelog": "..."
}}
```

        elif event_type == "push":
            commits = github_data.get("commits", [])
            repo_name = github_data.get("repository", {}).get("full_name", "")
            commit_messages = [c.get("message", "") for c in commits]

            return f"""
请为以下 GitHub Push 事件生成营销文案：

提交数量：{len(commits)}
仓库：{repo_name}
提交信息：{commit_messages}

请生成以下内容：

1. **Tweet** (280 字符以内):
   - 提及持续开发
   - 包含仓库链接

2. **LinkedIn 文章**:
   - 分享开发进展
   - 3-4 个主要改进

3. **简短更新描述**:
   - 1-2 句话

格式要求：
请以 JSON 格式返回：
```json
{{
  "tweet": "...",
  "linkedin": "...",
  "changelog": "..."
}}
```

        else:
            raise ValueError(f"Unknown event type: {event_type}")

    def _parse_response(self, content: str) -> Dict[str, str]:
        """解析 AI 响应，提取 JSON 部分"""

        # 尝试提取 JSON
        import re
        import json

        # 查找 JSON 代码块
        json_match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)

        if json_match:
            json_content = json_match.group(1)
            try:
                return json.loads(json_content)
            except json.JSONDecodeError:
                print(f"JSON 解析失败，尝试其他方式")
                # 如果失败，尝试直接解析整个响应
                pass

        # 尝试直接解析整个响应
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            print(f"JSON 解析失败，使用正则提取")
            # 最后手段：手动提取
            result = {}
            # 提取 tweet
            tweet_match = re.search(r'"tweet"\s*:\s*"([^"]+)"', content)
            if tweet_match:
                result["tweet"] = tweet_match.group(1)

            # 提取 linkedin
            linkedin_match = re.search(r'"linkedin"\s*:\s*"([^"]+)"', content)
            if linkedin_match:
                result["linkedin"] = linkedin_match.group(1)

            # 提取 changelog
            changelog_match = re.search(r'"changelog"\s*:\s*"([^"]+)"', content)
            if changelog_match:
                result["changelog"] = changelog_match.group(1)

            return result

    def estimate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """估算 OpenAI API 成本"""
        # GPT-4 Turbo 价格（2026）
        # Input: $0.01 per 1K tokens
        # Output: $0.03 per 1K tokens
        input_cost = (prompt_tokens / 1000) * 0.01
        output_cost = (completion_tokens / 1000) * 0.03
        return input_cost + output_cost
