import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# 10 条企业级脏数据 + 人工标准真值（Ground Truth / 黄金数据集）
# 业务统一口径：
#   1) 金额取客户最终实付金额（元），免费为 0
#   2) 日期区间含首尾（如 12.7-12.11 为 5 天），一周=7天，半个月=15天，未提及天数填 0
golden_dataset = [
    {"id": 1,  "raw_text": "一共付了五百元整，周期是持续五天",                     "true_amount": 500,   "true_days": 5},
    {"id": 2,  "raw_text": "大概一千二百五十块吧，时间12.7-12.11",                  "true_amount": 1250,  "true_days": 5},
    {"id": 3,  "raw_text": "这次是老客户免费赠送，用了三天",                        "true_amount": 0,     "true_days": 3},
    {"id": 4,  "raw_text": "实收两千三百元，服务期整整两周",                        "true_amount": 2300,  "true_days": 14},
    {"id": 5,  "raw_text": "转账 399.5 块，从 5月1号 到 5月3号",                    "true_amount": 399.5, "true_days": 3},
    {"id": 6,  "raw_text": "原价1000元，老客打八折实付八百，用十天",                 "true_amount": 800,   "true_days": 10},
    {"id": 7,  "raw_text": "订单满600减100，客户最终付了五百，租期1周",              "true_amount": 500,   "true_days": 7},
    {"id": 8,  "raw_text": "签约1.2万，试用半个月",                                "true_amount": 12000, "true_days": 15},
    {"id": 9,  "raw_text": "补交了三百块差价，没说用几天",                          "true_amount": 300,   "true_days": 0},
    {"id": 10, "raw_text": "王总介绍的VIP，说好给八十八块八，6月10日至6月15日",      "true_amount": 88.8,  "true_days": 6},
]

# 当前是 v1 旧版提示词（Baseline 基准线，故意不写细口径，用来暴露真实翻车率）
system_prompt = (
    "你是企业数据清洗专家。请从用户的脏数据文本中提取金额(amount，纯数字，免费则为0)和天数(days，整数)。"
"如果文本给出的是日期区间，必须按包含首尾日计算（公式:结束日-开始日+1,例如2.7-2.12应为6天）"
    "必须严格输出合法的 JSON 格式，例如：{\"amount\": 500, \"days\": 5}，严禁输出任何多余解释。"
)

total = len(golden_dataset)
parse_ok = 0
amount_ok = 0
days_ok = 0
exact_match = 0
total_time = 0.0

print(f"=== 开始执行 Eval 量化评测（样本量 N={total}）===\n")

for item in golden_dataset:
    start_t = time.time()
    try:
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": item["raw_text"]}
            ],
            "temperature": 0,
            "response_format": {"type": "json_object"}
        }

        response = requests.post(url, headers=headers, json=payload, timeout=30)
        elapsed = time.time() - start_t
        total_time += elapsed

        data = response.json()
        reply_text = data["choices"][0]["message"]["content"]
        clean_data = json.loads(reply_text)
        parse_ok += 1

        pred_amount = clean_data.get("amount")
        pred_days = clean_data.get("days")

        # 与人工标准真值（Ground Truth）比对
        is_amount_right = (pred_amount == item["true_amount"])
        is_days_right = (pred_days == item["true_days"])

        if is_amount_right:
            amount_ok += 1
        if is_days_right:
            days_ok += 1

        if is_amount_right and is_days_right:
            exact_match += 1
            print(f"[PASS] #{item['id']:02d} ({elapsed:.2f}s) | 预测:({pred_amount}, {pred_days})")
        else:
            print(
                f"[FAIL] #{item['id']:02d} ({elapsed:.2f}s) | "
                f"预测:({pred_amount}, {pred_days}) vs 真值:({item['true_amount']}, {item['true_days']}) | "
                f"原文:{item['raw_text']}"
            )

    except Exception as e:
        elapsed = time.time() - start_t
        total_time += elapsed
        print(f"[ERROR] #{item['id']:02d} ({elapsed:.2f}s) | 异常:{e}")

print("\n=== Eval 量化成绩单（v2 Optimized）===")
print(f"JSON 解析成功率 (Parse Rate)      : {parse_ok}/{total} ({parse_ok / total * 100:.1f}%)")
print(f"金额准确率 (Amount Accuracy)      : {amount_ok}/{total} ({amount_ok / total * 100:.1f}%)")
print(f"天数准确率 (Days Accuracy)        : {days_ok}/{total} ({days_ok / total * 100:.1f}%)")
print(f"全字段完全匹配率 (Exact Match)    : {exact_match}/{total} ({exact_match / total * 100:.1f}%)")
print(f"单条平均耗时 (Avg Latency)        : {total_time / total:.2f} 秒")
