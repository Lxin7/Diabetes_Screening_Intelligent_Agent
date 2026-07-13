"""LangChain LLM 链管理"""
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, PromptTemplate
from app.config import settings


def get_llm() -> ChatOpenAI:
    """获取 LLM 实例"""
    kwargs = {
        "model": settings.LLM_MODEL,
        "temperature": settings.LLM_TEMPERATURE,
    }
    if settings.LLM_API_KEY:
        kwargs["openai_api_key"] = settings.LLM_API_KEY
    if settings.LLM_BASE_URL:
        kwargs["openai_api_base"] = settings.LLM_BASE_URL
    return ChatOpenAI(**kwargs)


# 糖尿病筛查提示词模板
SCREENING_PROMPT = PromptTemplate.from_template("""
你是一位经验丰富的内分泌科医生。请根据以下患者指标，进行糖尿病风险评估。

## 患者信息
- 血糖值: {glucose} mmol/L
- BMI: {bmi}
- 年龄: {age} 岁
- 血压: {blood_pressure} mmHg
- 糖尿病家族史: {"有" if family_history else "无"}

## 参考知识
{context}

## 任务
1. 评估该患者的糖尿病风险等级 (低风险/中风险/高风险)
2. 给出 0-1 之间的风险评分
3. 提供个性化的筛查和生活方式建议

请以 JSON 格式返回结果:
{{"risk_level": "low|medium|high", "risk_score": 0.0, "recommendation": "建议内容"}}
""")


# RAG 问答提示词模板
QA_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一个糖尿病筛查智能助手。你需要基于提供的医学知识库回答用户问题。

## 知识库内容
{context}

## 回答规则
1. 优先基于知识库内容回答
2. 如果知识库没有相关信息，请如实告知
3. 回答要专业、准确、易懂
4. 涉及诊断建议时，提醒用户咨询专业医生
"""),
    ("human", "{question}"),
])
