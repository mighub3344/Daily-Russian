
import os
import requests
from datetime import datetime

API_KEY = os.environ["GROQ_API_KEY"]

MODEL = "llama-3.3-70b-versatile"

today = datetime.now().strftime("%Y-%m-%d")

prompt = f"""
你是一名专业的俄语教师，负责制作每日俄语学习材料。

请生成今天（{today}）的俄语学习文章。

要求：
1. 难度从A1开始，逐步提高到B1。
2. 主题可以是日常生活、新闻、商务、旅行、小说或对话。
3. 俄语内容约150-250词。
4. 使用自然、地道的俄语。

严格按照以下Markdown结构输出：

# Русский язык — {today}

## 1. Текст на русском
俄语原文

## 2. 中文翻译
完整中文翻译

## 3. Новые слова
制作15个单词表格，包含俄语、词性、中文和例句。

## 4. Грамматика
讲解2个重要语法知识，使用例句。

## 5. Полезные выражения
列出5个实用表达及中文解释。

## 6. Практика
设计3道练习题，并在文末提供答案。
"""

url = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

data = {
    "model": MODEL,
    "messages": [
        {
            "role": "user",
            "content": prompt
        }
    ],
    "temperature": 0.7
}

response = requests.post(
    url,
    headers=headers,
    json=data,
    timeout=120
)

response.raise_for_status()

content = response.json()["choices"][0]["message"]["content"]

os.makedirs("articles", exist_ok=True)

filename = f"articles/{today}.md"

with open(filename, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Successfully generated: {filename}")
