# 🩺 糖尿病筛查智能助手 (Diabetes Screening Intelligent Agent)

> 基于 **RAG**（检索增强生成）与**大语言模型**的糖尿病辅助筛查系统。前后端分离架构，支持智能风险评估与医学知识问答。

---

## 🏗️ 技术栈

| 层级 | 技术 |
|------|------|
| **前端** | React 18 + Axios |
| **后端** | Python FastAPI + Uvicorn |
| **数据库** | PostgreSQL 16 + SQLAlchemy (async) |
| **AI 框架** | LangChain + LangGraph |
| **向量存储** | ChromaDB |
| **LLM** | OpenAI 兼容接口 (GPT-4o / 任意兼容模型) |
| **容器化** | Docker + Docker Compose |

---

## 📁 项目结构

```
Diabetes_Screening_Intelligent_Agent/
├── README.md
├── .gitignore
├── docker-compose.yml
│
├── backend/                         # FastAPI 后端
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── main.py                  # 应用入口
│   │   ├── config.py                # 全局配置 (pydantic-settings)
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── screening.py     # 筛查 API
│   │   │       └── chat.py          # 智能问答 API
│   │   ├── core/
│   │   │   ├── rag_engine.py        # RAG 检索引擎
│   │   │   ├── llm_chain.py         # LLM 链 & 提示词
│   │   │   └── embeddings.py        # Embedding 管理
│   │   ├── db/
│   │   │   ├── database.py          # 数据库连接
│   │   │   └── models.py            # ORM 模型
│   │   └── schemas/
│   │       └── screening.py         # Pydantic 校验
│   └── data/                        # 向量存储 & 知识文档
│
└── frontend/                        # React 前端
    ├── Dockerfile
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── index.js
        ├── App.js                   # 主组件 (Tab 切换)
        ├── components/
        │   ├── ScreeningForm.js     # 筛查表单 & 结果展示
        │   └── ChatPanel.js         # RAG 智能问答面板
        ├── services/
        │   └── api.js               # 后端 API 封装
        └── styles/
            └── App.css              # 全局样式
```

---

## 🚀 快速开始

### 前置要求

- **Docker** & **Docker Compose** (推荐)
- 或本地安装 **Python 3.12+**、**Node.js 20+**、**PostgreSQL 16**

### 方式一: Docker Compose (推荐)

```bash
# 1. 克隆仓库
git clone https://github.com/<your-username>/Diabetes_Screening_Intelligent_Agent.git
cd Diabetes_Screening_Intelligent_Agent

# 2. 配置环境变量
cp backend/.env.example backend/.env
# 编辑 backend/.env 填入你的 LLM_API_KEY

# 3. 一键启动
docker compose up -d

# 4. 访问
# 前端: http://localhost:3000
# 后端 API 文档: http://localhost:8000/docs
```

### 方式二: 本地开发

#### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入 LLM_API_KEY

# 启动 PostgreSQL (需要本地安装或 Docker)
docker run -d --name pg-diabetes -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=diabetes_screening -p 5432:5432 postgres:16-alpine

# 启动后端
uvicorn app.main:app --reload --port 8000
```

#### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm start
# 访问 http://localhost:3000
```

---

## 📡 API 接口

### 糖尿病筛查

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/screenings` | 提交筛查 → AI 返回风险评估 |
| `GET` | `/api/v1/screenings/{id}` | 查询单条筛查记录 |
| `GET` | `/api/v1/screenings?patient_id=P001` | 按患者查询筛查列表 |

### 智能问答

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/chat` | RAG 智能问答 |
| `GET` | `/api/v1/chat/{session_id}/history` | 获取会话历史 |

### 示例请求

```bash
# 提交筛查
curl -X POST http://localhost:8000/api/v1/screenings \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "P001",
    "glucose": 6.8,
    "bmi": 27.5,
    "age": 55,
    "blood_pressure": 145,
    "family_history": 1
  }'

# 智能问答
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test_session",
    "message": "空腹血糖6.8需要担心吗？"
  }'
```

---

## 🧠 RAG 工作流程

```
用户输入 (筛查数据 / 自然语言问题)
        │
        ▼
┌───────────────────┐
│  Embedding 模型    │  ← 将查询转为向量
└───────┬───────────┘
        │
        ▼
┌───────────────────┐
│  ChromaDB 向量检索 │  ← 语义相似度匹配
│  (糖尿病医学知识库) │
└───────┬───────────┘
        │
        ▼
┌───────────────────┐
│  召回 Top-K 文档块  │  ← 相关知识片段
└───────┬───────────┘
        │
        ▼
┌───────────────────┐
│  LLM 生成回答      │  ← Prompt = 知识上下文 + 用户查询
│  (GPT-4o 等)      │
└───────┬───────────┘
        │
        ▼
    结构化输出 (风险评估 / 问答回复)
```

### 导入知识文档

```python
from app.core.rag_engine import rag_engine

# 将糖尿病相关 PDF/TXT 导入向量库
rag_engine.ingest_documents("./data/knowledge/")
```

---

## 📝 开发计划

- [x] 项目基础框架搭建
- [x] 筛查 API + RAG 问答 API
- [x] React 前端界面
- [x] Docker 容器化
- [ ] 用户认证与权限管理
- [ ] 知识库管理界面 (文档上传/管理)
- [ ] 筛查报告 PDF 导出
- [ ] 多轮对话上下文管理
- [ ] 数据可视化仪表盘
- [ ] 移动端适配

---

## 📄 License

MIT License

---

> ⚠️ **免责声明**: 本系统仅作为辅助筛查工具，不能替代专业医疗诊断。如有健康问题，请咨询执业医师。
