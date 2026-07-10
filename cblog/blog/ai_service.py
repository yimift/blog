from django.conf import settings
from openai import OpenAI


def get_client():
    return OpenAI(
        api_key=settings.AI_API_KEY,
        base_url=settings.AI_BASE_URL,
    )


def generate_blog_content(title: str, keywords: str = "") -> str:
    client = get_client()
    prompt = f"""你是美食博客写作助手。请根据以下信息写一篇博客正文。

标题：{title}
关键词：{keywords or '无'}

要求：
1. 使用 HTML 格式输出（可直接放入富文本编辑器），包含 <h2>、<p>、<ul>、<pre><code> 等标签
2. 结构清晰，有小标题和段落
3. 如有代码示例，用 <pre><code> 包裹
4. 语气专业、易懂，中文写作
5. 只输出 HTML 正文，不要输出 markdown，不要加 ```html 代码块标记"""

    response = client.chat.completions.create(
        model=settings.AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        stream=False,
        max_tokens=2000,
    )

    message = response.choices[0].message
    content = message.content or ""
    if not content and getattr(message, "reasoning_content", None):
        content = message.reasoning_content
    return content.strip()