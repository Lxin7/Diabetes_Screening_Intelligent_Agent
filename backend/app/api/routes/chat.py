"""RAG 智能问答 API 路由"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import ChatHistory
from app.schemas.screening import ChatRequest, ChatResponse
from app.core.llm_chain import get_llm, QA_PROMPT
from app.core.rag_engine import rag_engine

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """RAG 智能问答接口"""

    # 1. 检索相关知识
    docs = rag_engine.retrieve(request.message, top_k=5)
    context = rag_engine.format_context(docs) if docs else "暂无相关知识库内容。"

    # 2. 生成回答
    llm = get_llm()
    messages = QA_PROMPT.format_messages(context=context, question=request.message)
    response = await llm.ainvoke(messages)

    # 3. 组装来源
    sources = [
        {
            "source": d.metadata.get("source", "未知来源"),
            "page": d.metadata.get("page", None),
            "snippet": d.page_content[:200],
        }
        for d in docs
    ]

    # 4. 保存对话记录
    chat_record = ChatHistory(
        session_id=request.session_id,
        role="user",
        content=request.message,
    )
    db.add(chat_record)

    assistant_record = ChatHistory(
        session_id=request.session_id,
        role="assistant",
        content=response.content,
        sources=sources,
    )
    db.add(assistant_record)
    await db.commit()

    return ChatResponse(
        session_id=request.session_id,
        content=response.content,
        sources=sources,
    )


@router.get("/chat/{session_id}/history")
async def get_chat_history(session_id: str, db: AsyncSession = Depends(get_db)):
    """获取会话历史"""
    from sqlalchemy import select

    stmt = (
        select(ChatHistory)
        .where(ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.asc())
    )
    result = await db.execute(stmt)
    records = result.scalars().all()

    return [
        {
            "role": r.role,
            "content": r.content,
            "sources": r.sources,
            "created_at": r.created_at.isoformat(),
        }
        for r in records
    ]
