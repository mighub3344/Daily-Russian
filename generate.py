
import os
import re
import time
import requests
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

# ==============================
# 1. 基础配置
# ==============================

API_KEY = os.environ.get("GROQ_API_KEY")

if not API_KEY:
    raise ValueError(
        "Missing GROQ_API_KEY. Please configure GitHub Secrets."
    )

MODEL = "openai/gpt-oss-120b"

API_URL = "https://api.groq.com/openai/v1/chat/completions"

# 使用塔什干当地日期
today_date = datetime.now(ZoneInfo("Asia/Tashkent")).date()
today = today_date.strftime("%Y-%m-%d")

# 学习起始日期
START_DATE = date(2026, 12, 20)

# 自动计算学习天数
learning_day = max(1, (today_date - START_DATE).days + 1)

# 自动调整俄语难度
if learning_day <= 30:
    level = "A1"
elif learning_day <= 90:
    level = "A2"
else:
    level = "B1"


# ==============================
# 2. 学习主题
# ==============================

topics = [
    "日常生活与社交",
    "俄罗斯年轻人口语",
    "购物、餐厅与交通",
    "旅行与酒店",
    "商务沟通与谈判",
    "国际贸易与进出口",
    "公司注册与企业管理",
    "银行、财务与税务",
    "法律与合同",
    "工程建设与项目管理",
    "俄罗斯及中亚社会经济",
    "职场交流与办公室生活",
    "电话沟通与邮件交流",
    "朋友聊天与情感表达",
    "科技、文化与新闻",
]

topic = topics[(learning_day - 1) % len(topics)]


# ==============================
# 3. 读取近期文章，避免重复
# ==============================

recent_titles = []

for i in range(1, 31):

    old_date = today_date - timedelta(days=i)

    old_file = f"articles/{old_date.strftime('%Y-%m-%d')}.md"

    if os.path.exists(old_file):

        with open(old_file, "r", encoding="utf-8") as f:

            first_line = f.readline().strip()

            if first_line:
                recent_titles.append(first_line)

recent_text = "\n".join(recent_titles) if recent_titles else "暂无历史文章"


# ==============================
# 4. 生成学习提示词
# ==============================

prompt = f"""
# 角色设定

你是一名俄罗斯本土俄语教师，拥有丰富的对外俄语教学经验，
尤其擅长向中文母语者教授俄语。

你的学生是一名中国人，目前在俄罗斯及中亚地区工作和生活，
涉及国际贸易、进出口、公司注册、法律、财务、工程建设和项目管理。

你的任务是帮助学生提高实用俄语水平，
能够自然地进行日常交流、商务沟通和工作交流。

# 教学原则

1. 使用俄罗斯本土人日常真正使用的俄语。
2. 优先选择高频词汇、简单语法和自然口语。
3. 避免复杂句式、生僻词汇和过于书面化的表达。
4. 适当介绍俄罗斯年轻人的流行词汇、俚语和网络用语。
5. 区分正式俄语、商务俄语和日常口语。
6. 专业内容必须保证术语准确。
7. 所有知识点使用中文解释。
8. 不要使用不自然的机器翻译式表达。
9. 难度循序渐进，不要突然增加复杂词汇和语法。
10. 适当复习之前学过的词汇和语法，但不要重复整篇文章。

# 今日学习任务

日期：{today}
学习天数：第 {learning_day} 天
当前学习等级：{level}
今日推荐主题：{topic}

请根据以上信息生成今天的俄语学习文章。

# 文章内容要求

1. 俄语原文约150-250词。
2. 文章主题围绕真实生活或工作场景。
3. 可以使用文章、新闻风格、故事或对话形式。
4. 根据当前等级控制词汇和语法难度。
5. A1阶段使用简单句和基础词汇。
6. A2阶段增加常见复合句和日常交流表达。
7. B1阶段增加商务交流、观点表达和复杂一些的句式。
8. 适当加入俄罗斯人真实使用的口语表达。
9. 不要为了增加难度而使用生僻词汇。
10. 尽量避免与近期文章重复主题、场景和内容。
11. 文章中的俄语表达必须符合俄罗斯本土语言习惯。

# 近期文章标题

以下是最近30天已经生成的文章，请尽量避免重复：

{recent_text}

# 严格按照以下Markdown结构输出

# Русский язык — {today}

**Уровень:** {level}

**Тема:** 今日主题的俄语名称及中文名称

## 1. Текст на русском

提供完整的俄语文章或对话。

要求：
- 俄语原文约150-250词。
- 不要在俄语原文中插入中文。
- 保持自然的俄语表达。
- 对较难的俄语单词适当标注重音。
- 不需要给所有单词标注重音。

## 2. 中文翻译

提供完整、准确、自然的中文翻译。
按照原文段落对应翻译。

## 3. Новые слова

挑选文章中较难、不常见或值得学习的词汇和固定搭配，不限制数量。

简单常见的词汇无需解释，不要为了凑数量而添加词汇。

使用Markdown表格：

| № | Русское слово | 词性/原形 | 中文意思 | Пример |
|---|---|---|---|---|

要求：
- 名词标注阴性、阳性或中性。
- 动词提供未完成体和完成体（如有）。
- 形容词提供原形。
- 例句使用简单、自然的俄语，并附中文翻译。
- 优先选择日常高频和工作实用词汇。

## 4. Грамматика

选择2个文章中出现的重要语法知识。

每个知识点包括：
- 语法规则的中文解释。
- 俄语例句。
- 中文翻译。
- 实际使用场景。

避免复杂的语法理论。

## 5. Полезные выражения

整理2个俄罗斯人日常常用的表达。

格式：
- 俄语表达
- 中文意思
- 使用场景
- 是否属于正式表达、日常口语或年轻人用语。

优先选择可以直接用于聊天和工作交流的表达。

## 6. Практика

设计3道练习题：

1. 一道中译俄。
2. 一道俄语词汇或语法选择题。
3. 一道根据文章内容回答问题。

最后提供参考答案。

# 最终要求

- 严格使用上述Markdown结构。
- 全部内容使用Markdown格式。
- 不要输出与学习无关的开场白和结束语。
- 不要省略任何一个章节。
- 确保俄语语法和表达准确。
- 以实用、自然、简单、地道为第一原则。
"""


# ==============================
# 5. 调用 Groq API（自动重试）
# ==============================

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
    "temperature": 0.7,
    "max_tokens": 5000
}

content = None

for attempt in range(1, 4):

    try:

        print(f"Generating article... Attempt {attempt}/3")

        response = requests.post(
            API_URL,
            headers=headers,
            json=data,
            timeout=180
        )

        if response.status_code != 200:
            print(f"API Error: {response.status_code}")
            print(response.text[:2000])

        response.raise_for_status()

        result = response.json()

        content = result["choices"][0]["message"]["content"]

        if not content or not content.strip():
            raise ValueError("API returned empty content")

        break

    except (requests.RequestException, ValueError, KeyError) as e:

        print(f"Attempt {attempt} failed: {e}")

        if attempt == 3:
            raise

        time.sleep(attempt * 10)


# ==============================
# 6. 检查文章完整性
# ==============================

required_sections = [
    "## 1. Текст на русском",
    "## 2. 中文翻译",
    "## 3. Новые слова",
    "## 4. Грамматика",
    "## 5. Полезные выражения",
    "## 6. Практика",
]

for section in required_sections:

    if section not in content:

        raise ValueError(f"Missing section: {section}")


# 检查俄语原文长度
match = re.search(
    r"## 1\. Текст на русском\s*(.*?)\s*## 2\.",
    content,
    re.DOTALL
)

if not match:

    raise ValueError("Cannot find Russian article")

russian_text = match.group(1)

words = re.findall(
    r"[А-Яа-яЁё]+(?:[-'][А-Яа-яЁё]+)*",
    russian_text
)

word_count = len(words)

if word_count < 120:

    raise ValueError(
        f"Russian article is too short: {word_count} words"
    )


# ==============================
# 7. 保存文章
# ==============================

os.makedirs("articles", exist_ok=True)

filename = f"articles/{today}.md"

with open(filename, "w", encoding="utf-8") as f:

    f.write(content.strip() + "\n")


# ==============================
# 8. 输出运行结果
# ==============================

print("=" * 40)

print("Successfully generated!")

print(f"Date: {today}")

print(f"Learning day: {learning_day}")

print(f"Russian level: {level}")

print(f"Topic: {topic}")

print(f"Russian words: {word_count}")

print(f"Saved to: {filename}")

print("=" * 40)
