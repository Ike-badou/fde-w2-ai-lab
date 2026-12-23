import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "system", "content": "你是一个严谨的资深 FDE 工程师，只用两句话回答问题。"},
        {"role": "user", "content": "用大白话告诉我，为什么企业落地 AI 不能只靠实习生写的聊天 Demo？"}
    ],
    "temperature": 0.2
}

response = requests.post(url, headers=headers, json=payload, timeout=30)
print("HTTP 状态码:", response.status_code)

data = response.json()
reply = data["choices"][0]["message"]["content"]
print("DeepSeek 回复:\n", reply)
