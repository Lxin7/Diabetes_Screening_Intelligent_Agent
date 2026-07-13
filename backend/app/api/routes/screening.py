"""糖尿病筛查 API 路由"""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import ScreeningRecord
from app.schemas.screening import ScreeningInput, ScreeningOutput
from app.core.llm_chain import get_llm, SCREENING_PROMPT
from app.core.rag_engine import rag_engine

router = APIRouter()


@router.post("/screenings", response_model=ScreeningOutput, status_code=201)
async def create_screening(input_data: ScreeningInput, db: AsyncSession = Depends(get_db)):
    """提交糖尿病筛查并获取 AI 风险评估"""

    # 1. RAG 检索相关知识
    query = f"糖尿病筛查 血糖{input_data.glucose} BMI{input_data.bmi} 年龄{input_data.age}"
    docs = rag_engine.retrieve(query, top_k=5)
    context = rag_engine.format_context(docs) if docs else "暂无参考知识库内容，请基于医学常识进行评估。"

    # 2. LLM 风险评估
    llm = get_llm()
    prompt_text = SCREENING_PROMPT.format(
        glucose=input_data.glucose,
        bmi=input_data.bmi,
        age=input_data.age,
        blood_pressure=input_data.blood_pressure,
        family_history=input_data.family_history,
        context=context,
    )
    response = await llm.ainvoke(prompt_text)

    # 3. 解析 LLM 返回结果
    try:
        content = response.content.strip()
        # 处理可能的 JSON 包裹
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        result = json.loads(content)
    except (json.JSONDecodeError, IndexError):
        result = {
            "risk_level": "unknown",
            "risk_score": 0.0,
            "recommendation": content,
        }

    # 4. 保存到数据库
    record = ScreeningRecord(
        patient_id=input_data.patient_id,
        glucose=input_data.glucose,
        bmi=input_data.bmi,
        age=input_data.age,
        blood_pressure=input_data.blood_pressure,
        family_history=input_data.family_history,
        risk_level=result.get("risk_level", "unknown"),
        risk_score=result.get("risk_score", 0.0),
        recommendation=result.get("recommendation", ""),
        analysis_detail={
            "raw_response": content,
            "retrieved_docs": [
                {"source": d.metadata.get("source", ""), "content": d.page_content[:200]}
                for d in docs
            ],
        },
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    return record


@router.get("/screenings/{screening_id}", response_model=ScreeningOutput)
async def get_screening(screening_id: int, db: AsyncSession = Depends(get_db)):
    """查询历史筛查记录"""
    record = await db.get(ScreeningRecord, screening_id)
    if not record:
        raise HTTPException(status_code=404, detail="筛查记录不存在")
    return record


@router.get("/screenings", response_model=list[ScreeningOutput])
async def list_screenings(
    patient_id: str | None = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """查询筛查记录列表"""
    from sqlalchemy import select

    stmt = select(ScreeningRecord)
    if patient_id:
        stmt = stmt.where(ScreeningRecord.patient_id == patient_id)
    stmt = stmt.order_by(ScreeningRecord.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()
