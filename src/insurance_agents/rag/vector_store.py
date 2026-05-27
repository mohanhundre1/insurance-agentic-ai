"""FAISS-backed RAG over insurance policy documents."""
from __future__ import annotations

from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from ..utils.config import settings
from ..utils.logging import get_logger

log = get_logger(__name__)


def _embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=settings.embedding_model)


def build_index(source_dir: str | Path) -> FAISS:
    """Load policy docs from a directory, chunk them, embed, and persist."""
    source_dir = Path(source_dir)
    if not source_dir.exists():
        raise FileNotFoundError(f"Policy source dir not found: {source_dir}")

    loader = DirectoryLoader(
        str(source_dir),
        glob="**/*.md",
        loader_cls=TextLoader,
        show_progress=True,
    )
    docs = loader.load()
    log.info("loaded_policy_docs", count=len(docs))

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_documents(docs)
    log.info("chunked_policy_docs", chunks=len(chunks))

    store = FAISS.from_documents(chunks, _embeddings())
    store.save_local(settings.vector_store_path)
    log.info("vector_store_saved", path=settings.vector_store_path)
    return store


def load_index() -> FAISS:
    """Load a previously persisted FAISS index."""
    return FAISS.load_local(
        settings.vector_store_path,
        _embeddings(),
        allow_dangerous_deserialization=True,
    )
