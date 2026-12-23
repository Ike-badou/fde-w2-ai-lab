import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

dirty_orders = [
    {"customer": "张三", "raw_text": "一共付了五百元整，周期是持续五天"},
    {"customer": "李四", "raw_text": "大概一千二百五十块吧，时间12.7-12.11"},
    {"customer": "王五", "raw_text": "这次是老客户免费赠送，用了三天"}
]

system_prompt = (
    "你是企业数据清洗专家。请从用户的脏数据文本中提取金额(amount，纯数字，免费则为0)和天数(days，整数)。"
    "必须严格输出合法的 JSON 格式，例如：{\"amount\": 500, \"days\": 5}，严禁输出任何多余解释。"
)

for order in dirty_orders:
    try:
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": order["raw_text"]}
            ],
            "temperature": 0,
            "response_format": {"type": "json_object"}
        }

        response = requests.post(url, headers=headers, json=payload, timeout=30)
        data = response.json()
        reply_text = data["choices"][0]["message"]["content"]

        # 二次拆包：把 AI 返回的 JSON 纯文本转成 Python 字典
        clean_data = json.loads(reply_text)
        amount = clean_data["amount"]
        days = clean_data["days"]

        if amount >= 500:
            print(f"[高额人工复核] 客户:{order['customer']} | 金额:{amount} | 天数:{days}")
        else:
            print(f"[自动放行] 客户:{order['customer']} | 金额:{amount} | 天数:{days}")

    except Exception as e:
        print(f"[清洗失败兜底] 客户:{order['customer']} | 原因:{e}")
