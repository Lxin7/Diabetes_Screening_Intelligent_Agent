"""Pydantic 数据校验模型"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ScreeningInput(BaseModel):
    """筛查输入"""
    patient_id: str = Field(..., description="患者唯一标识")
    glucose: float = Field(..., ge=0, le=50, description="血糖值 (mmol/L)")
    bmi: float = Field(..., ge=10, le=80, description="BMI")
    age: int = Field(..., ge=0, le=120, description="年龄")
    blood_pressure: float = Field(..., ge=0, le=300, description="收缩压 (mmHg)")
    family_history: int = Field(default=0, ge=0, le=1, description="糖尿病家族史 (0=无, 1=有)")


class ScreeningOutput(BaseModel):
    """筛查输出"""
    id: int
    patient_id: str
    glucose: float
    bmi: float
    age: int
    blood_pressure: float
    family_history: int
    risk_level: str
    risk_score: float
    recommendation: Optional[str] = None
    analysis_detail: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """聊天请求"""
    session_id: str = Field(..., description="会话ID")
    message: str = Field(..., description="用户消息")


class ChatResponse(BaseModel):
    """聊天响应"""
    session_id: str
    role: str = "assistant"
    content: str
    sources: Optional[list[dict]] = None
