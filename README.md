# FDE W2 AI Lab — 大模型企业脏数据清洗与结构化流水线

本项目记录 FDE/ADE 转型第 2 周的工程实践：从原生 Python 异常兜底出发，不依赖黑盒 SDK，直接通过 HTTP `POST` 调用 DeepSeek API，利用严格 JSON 输出约束与二次拆包机制，将非结构化中文业务脏数据清洗为可直接入库和规则分流的标准字段。

## 项目结构

| 文件 | 作用 |
| :--- | :--- |
| `clean_orders.py` | 纯 Python 工程基础：`list`/`dict` + `for`/`if` + `try-except` 单条异常隔离兜底 |
| `ask_deepseek.py` | 原生 `requests.post` 调用 DeepSeek Chat Completions 接口（理解 `url`/`headers`/`payload` 与 `temperature`） |
| `ai_clean_orders.py` | 大模型脏数据清洗流水线：`temperature: 0` + `response_format: json_object` + `json.loads()` 二次拆包 + 高额人工复核（HITL）分流 |
| `eval_orders.py` | 10 条企业级黄金测试集（Ground Truth）自动化 Eval 评测脚本，输出 Parse Rate、字段级准确率、完全匹配率与单条平均耗时 |
| `.env.example` | 环境变量配置模板（真实密钥存放于本地 `.env`，已被 `.gitignore` 严格屏蔽） |
| `requirements.txt` | Python 依赖清单 |

## Eval 量化评测结果（N=10 黄金测试集）

通过 Error Analysis 发现 v1 基准版在起止日期区间（如 `12.7-12.11`）存在系统性少算 1 天偏差；在 v2 Prompt 中明确“包含首尾天数（`结束日 - 开始日 + 1`）”口径与 Few-Shot 示例后，全字段匹配率提升 30 个百分点：

| 评测指标 | v1 Baseline（旧版 Prompt） | v2 Optimized（口径锁定版） | 变化 |
| :--- | :--- | :--- | :--- |
| JSON 解析成功率 (Parse Rate) | 10/10 (100.0%) | 10/10 (100.0%) | 持平 |
| 金额准确率 (Amount Accuracy) | 10/10 (100.0%) | 10/10 (100.0%) | 持平 |
| 天数准确率 (Days Accuracy) | 7/10 (70.0%) | 10/10 (100.0%) | **+30.0%** |
| 全字段完全匹配率 (Exact Match) | 7/10 (70.0%) | 10/10 (100.0%) | **+30.0%** |
| 单条平均耗时 (Avg Latency) | 0.66 秒 | 0.57 秒 | -0.09 秒 |

## 本地运行方式

1. 创建并激活虚拟环境，安装依赖：
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. 复制 `.env.example` 为 `.env`，填入你的 DeepSeek API Key：
   ```env
   DEEPSEEK_API_KEY=sk-your-deepseek-api-key
   ```
3. 运行清洗流水线：
   ```powershell
   python ai_clean_orders.py
   ```
