"""数据库模型定义"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.sql import func

from app.db.database import Base


class ScreeningRecord(Base):
    """糖尿病筛查记录"""

    __tablename__ = "screening_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(64), index=True, comment="患者唯一标识")

    # 筛查指标
    glucose = Column(Float, comment="血糖值 (mmol/L)")
    bmi = Column(Float, comment="身体质量指数")
    age = Column(Integer, comment="年龄")
    blood_pressure = Column(Float, comment="血压 (mmHg)")
    family_history = Column(Integer, default=0, comment="家族史 (0=无, 1=有)")

    # AI 分析结果
    risk_level = Column(String(32), comment="风险等级: low/medium/high")
    risk_score = Column(Float, comment="风险评分 0-1")
    recommendation = Column(Text, comment="筛查建议")

    # 完整分析报告 (JSON)
    analysis_detail = Column(JSON, comment="详细分析结果")

    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")


class ChatHistory(Base):
    """对话历史"""

    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, comment="会话标识")
    role = Column(String(16), comment="角色: user / assistant")
    content = Column(Text, comment="消息内容")
    sources = Column(JSON, comment="RAG 召回来源")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
