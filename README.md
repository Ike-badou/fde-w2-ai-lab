# FDE W2 AI Lab — 大模型企业脏数据清洗与结构化流水线

本项目记录 FDE/ADE 转型第 2 周的工程实践：从原生 Python 异常兜底出发，不依赖黑盒 SDK，直接通过 HTTP `POST` 调用 DeepSeek API，利用严格 JSON 输出约束与二次拆包机制，将非结构化中文业务脏数据清洗为可直接入库和规则分流的标准字段。

## 项目结构

| 文件 | 作用 |
| :--- | :--- |
| `clean_orders.py` | 纯 Python 工程基础：`list`/`dict` + `for`/`if` + `try-except` 单条异常隔离兜底 |
| `ask_deepseek.py` | 原生 `requests.post` 调用 DeepSeek Chat Completions 接口（理解 `url`/`headers`/`payload` 与 `temperature`） |
| `ai_clean_orders.py` | 大模型脏数据清洗流水线：`temperature: 0` + `response_format: json_object` + `json.loads()` 二次拆包 + 高额人工复核（HITL）分流 |
| `.env.example` | 环境变量配置模板（真实密钥存放于本地 `.env`，已被 `.gitignore` 严格屏蔽） |
| `requirements.txt` | Python 依赖清单 |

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
