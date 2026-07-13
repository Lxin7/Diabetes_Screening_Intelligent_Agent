"""RAG 检索引擎 — 文档加载、分块、向量化与检索"""
import os
from typing import List, Optional
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from app.config import settings
from app.core.embeddings import get_embeddings


class RAGEngine:
    """RAG 检索引擎：管理文档加载、向量存储与语义检索"""

    def __init__(self):
        self.embeddings = get_embeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", "。", ".", " ", ""],
        )
        self._vector_store: Optional[Chroma] = None

    @property
    def vector_store(self) -> Chroma:
        """懒加载向量存储"""
        if self._vector_store is None:
            os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
            self._vector_store = Chroma(
                embedding_function=self.embeddings,
                persist_directory=settings.VECTOR_STORE_PATH,
            )
        return self._vector_store

    def load_documents(self, directory: str) -> List[Document]:
        """从目录加载文档 (支持 PDF 和 TXT)"""
        documents = []
        if os.path.isdir(directory):
            # 加载 PDF
            pdf_loader = DirectoryLoader(
                directory, glob="**/*.pdf", loader_cls=PyPDFLoader, show_progress=True
            )
            documents.extend(pdf_loader.load())

            # 加载 TXT
            txt_loader = DirectoryLoader(
                directory, glob="**/*.txt", loader_cls=TextLoader, show_progress=True
            )
            documents.extend(txt_loader.load())
        return documents

    def ingest_documents(self, directory: str) -> int:
        """导入文档到向量数据库，返回分块数量"""
        documents = self.load_documents(directory)
        if not documents:
            return 0

        chunks = self.text_splitter.split_documents(documents)
        self.vector_store.add_documents(chunks)
        return len(chunks)

    def retrieve(self, query: str, top_k: int = 5) -> List[Document]:
        """语义检索：返回最相关的 top_k 个文档块"""
        retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": top_k},
        )
        return retriever.invoke(query)

    def retrieve_with_scores(self, query: str, top_k: int = 5) -> List[tuple]:
        """带相似度分数的检索"""
        results = self.vector_store.similarity_search_with_score(query, k=top_k)
        return results

    def format_context(self, docs: List[Document]) -> str:
        """将检索结果格式化为 LLM 上下文"""
        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "未知来源")
            context_parts.append(f"[参考资料 {i}] (来源: {source})\n{doc.page_content}")
        return "\n\n".join(context_parts)


# 全局单例
rag_engine = RAGEngine()
