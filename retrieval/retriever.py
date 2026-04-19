import logging
from typing import Dict, List

from config.settings import TOP_K_RETRIEVAL
from retrieval.chroma_store import get_embeddings, get_or_create_collection

logger = logging.getLogger(__name__)


def retrieve_documents(query: str, top_k: int = TOP_K_RETRIEVAL) -> List[Dict]:
    """
    Retrieve top matching chunks for a query.
    """
    clean_query = str(query).strip()
    if not clean_query:
        return []

    try:
        embeddings_model = get_embeddings()
        query_embedding = embeddings_model.embed_query(clean_query)

        collection = get_or_create_collection()
        result = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        retrieved = []
        for doc, meta, dist in zip(documents, metadatas, distances):
            retrieved.append(
                {
                    "content": doc,
                    "metadata": meta or {},
                    "distance": dist,
                }
            )

        logger.info("[Retriever] Retrieved %d documents", len(retrieved))
        return retrieved

    except Exception as e:
        logger.error("[Retriever Error]: %s", str(e))
        return []


def format_retrieved_context(items: List[Dict]) -> str:
    """
    Convert retrieved items into a context block for the Research Agent.
    """
    if not items:
        return ""

    blocks = []
    for idx, item in enumerate(items, start=1):
        source = item.get("metadata", {}).get("source", "unknown_source")
        content = item.get("content", "").strip()

        blocks.append(
            f"""Evidence {idx}
Source: {source}
Content:
{content}
"""
        )

    return "\n\n".join(blocks)


def retrieve_context(query: str, top_k: int = TOP_K_RETRIEVAL) -> str:
    """
    Convenience function returning formatted context.
    """
    items = retrieve_documents(query=query, top_k=top_k)
    return format_retrieved_context(items)