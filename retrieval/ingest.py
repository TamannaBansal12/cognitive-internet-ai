import hashlib
import logging
import os
from pathlib import Path
from typing import Dict, List, Tuple

from config.settings import CHUNK_OVERLAP, CHUNK_SIZE, DOCS_PATH
from retrieval.chroma_store import add_documents, reset_collection

logger = logging.getLogger(__name__)


SUPPORTED_EXTENSIONS = {".txt", ".md"}


def read_text_file(file_path: Path) -> str:
    """
    Read plain text or markdown file.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def load_documents_from_folder(folder_path: str) -> List[Tuple[str, str]]:
    """
    Load raw documents from a folder.
    Returns list of (source_name, content).
    """
    docs: List[Tuple[str, str]] = []
    folder = Path(folder_path)

    if not folder.exists():
        logger.warning("[Ingest] Folder does not exist: %s", folder_path)
        return docs

    for file_path in folder.rglob("*"):
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            try:
                content = read_text_file(file_path).strip()
                if content:
                    docs.append((str(file_path), content))
            except Exception as e:
                logger.error("[Ingest] Failed reading %s: %s", file_path, str(e))

    logger.info("[Ingest] Loaded %d raw documents", len(docs))
    return docs


def split_text(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    """
    Simple chunking with overlap.
    """
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end == text_length:
            break

        start = max(end - chunk_overlap, 0)

    return chunks


def build_chunk_records(documents: List[Tuple[str, str]]) -> Tuple[List[str], List[str], List[Dict]]:
    """
    Build IDs, chunk texts, and metadata records.
    """
    ids: List[str] = []
    chunks: List[str] = []
    metadatas: List[Dict] = []

    for source_path, content in documents:
        doc_chunks = split_text(content, CHUNK_SIZE, CHUNK_OVERLAP)

        for idx, chunk in enumerate(doc_chunks):
            chunk_id = hashlib.md5(f"{source_path}-{idx}".encode("utf-8")).hexdigest()

            ids.append(chunk_id)
            chunks.append(chunk)
            metadatas.append(
                {
                    "source": source_path,
                    "chunk_index": idx,
                    "doc_type": Path(source_path).suffix.lower().replace(".", ""),
                }
            )

    return ids, chunks, metadatas


def ingest_documents(folder_path: str = DOCS_PATH, reset: bool = True) -> dict:
    """
    Full ingestion pipeline.
    """
    raw_docs = load_documents_from_folder(folder_path)

    if not raw_docs:
        return {
            "status": "failed",
            "documents_loaded": 0,
            "chunks_added": 0,
            "message": "No documents found for ingestion.",
        }

    ids, chunks, metadatas = build_chunk_records(raw_docs)

    if reset:
        reset_collection()

    add_documents(ids=ids, documents=chunks, metadatas=metadatas)

    return {
        "status": "success",
        "documents_loaded": len(raw_docs),
        "chunks_added": len(chunks),
        "message": f"Ingested {len(chunks)} chunks from {len(raw_docs)} documents.",
    }


if __name__ == "__main__":
    result = ingest_documents()
    print(result)