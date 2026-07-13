"""Embedding 模型管理"""
from langchain_openai import OpenAIEmbeddings
from app.config import settings


def get_embeddings() -> OpenAIEmbeddings:
    """获取 OpenAI Embedding 实例"""
    kwargs = {"model": settings.EMBEDDING_MODEL}
    if settings.LLM_API_KEY:
        kwargs["openai_api_key"] = settings.LLM_API_KEY
    if settings.LLM_BASE_URL:
        kwargs["openai_api_base"] = settings.LLM_BASE_URL
    return OpenAIEmbeddings(**kwargs)
