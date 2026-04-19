import logging
from typing import List

import chromadb
from chromadb.api.models.Collection import Collection
from langchain_ollama import OllamaEmbeddings

from config.settings import (
    CHROMA_COLLECTION,
    CHROMA_PATH,
    OLLAMA_BASE_URL,
    OLLAMA_EMBED_MODEL,
)

logger = logging.getLogger(__name__)


def get_chroma_client() -> chromadb.PersistentClient:
    """
    Return persistent Chroma client.
    """
    return chromadb.PersistentClient(path=CHROMA_PATH)


def get_embeddings() -> OllamaEmbeddings:
    """
    Return Ollama embedding model.
    """
    return OllamaEmbeddings(
        model=OLLAMA_EMBED_MODEL,
        base_url=OLLAMA_BASE_URL,
    )


def get_or_create_collection() -> Collection:
    """
    Return or create the main Chroma collection.
    """
    client = get_chroma_client()
    collection = client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        metadata={"domain": "financial_intelligence"},
    )
    return collection


def reset_collection() -> None:
    """
    Delete and recreate collection.
    Useful during re-ingestion.
    """
    client = get_chroma_client()

    try:
        client.delete_collection(CHROMA_COLLECTION)
        logger.info("[Chroma] Deleted existing collection: %s", CHROMA_COLLECTION)
    except Exception:
        logger.info("[Chroma] No existing collection to delete")

    client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        metadata={"domain": "financial_intelligence"},
    )
    logger.info("[Chroma] Recreated collection: %s", CHROMA_COLLECTION)


def add_documents(
    ids: List[str],
    documents: List[str],
    metadatas: List[dict],
) -> None:
    """
    Add embedded documents to Chroma.
    """
    if not documents:
        logger.warning("[Chroma] No documents provided for insertion")
        return

    embeddings_model = get_embeddings()
    embeddings = embeddings_model.embed_documents(documents)

    collection = get_or_create_collection()
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    logger.info("[Chroma] Added %d chunks", len(documents))