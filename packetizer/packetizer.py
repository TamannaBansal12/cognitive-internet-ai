import json
import logging
import re
from typing import Any, Dict, List

from langchain_core.prompts import ChatPromptTemplate
from config.llm import llm

logger = logging.getLogger(__name__)

ALLOWED_PACKET_TYPES = {"market", "financial", "forecast", "risk", "regulatory", "general"}

PROMPT = ChatPromptTemplate.from_template(
    """
You are a Cognitive Packetization Engine for a financial intelligence system.

Your task is to break a complex financial or market-related query into 3 to 5 structured reasoning tasks.

Each task MUST follow this exact JSON object format:
{{
  "id": integer,
  "type": "market | financial | forecast | risk | regulatory | general",
  "task": "clear and concise reasoning task"
}}

STRICT RULES:
- Return ONLY a valid JSON array
- Do NOT include markdown
- Do NOT include explanation or text outside JSON
- Ensure each task is distinct and meaningful
- Keep task descriptions short, specific, and actionable

User Query:
{query}
"""
)


def safe_json_parse(text: str) -> List[Dict[str, Any]]:
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, list) else []
    except Exception:
        match = re.search(r"\[\s*{.*}\s*\]", text, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group())
                return parsed if isinstance(parsed, list) else []
            except Exception:
                pass
    return []


def normalize_packet_type(packet_type: Any) -> str:
    normalized = str(packet_type).strip().lower()
    return normalized if normalized in ALLOWED_PACKET_TYPES else "general"


def validate_packets(packets: List[Dict[str, Any]], original_query: str) -> List[Dict[str, Any]]:
    validated: List[Dict[str, Any]] = []

    for i, packet in enumerate(packets, start=1):
        if not isinstance(packet, dict):
            continue

        task_text = str(packet.get("task", "")).strip()
        if not task_text:
            continue

        validated.append(
            {
                "id": i,
                "type": normalize_packet_type(packet.get("type", "general")),
                "task": task_text,
            }
        )

    if not validated:
        validated = [
            {"id": 1, "type": "market", "task": f"Analyze the market context of: {original_query}"},
            {"id": 2, "type": "financial", "task": f"Analyze the financial/business impact of: {original_query}"},
            {"id": 3, "type": "forecast", "task": f"Forecast future implications of: {original_query}"},
        ]

    return validated[:5]


def packetize(query: str) -> List[Dict[str, Any]]:
    try:
        clean_query = str(query).strip()
        if not clean_query:
            logger.warning("[Packetizer] Empty query received")
            return [{"id": 1, "type": "general", "task": "Handle empty user query"}]

        logger.info("[Packetizer] Processing query: %s", clean_query)

        chain = PROMPT | llm
        response = chain.invoke({"query": clean_query})
        raw_output = response.content.strip()

        packets = safe_json_parse(raw_output)
        validated_packets = validate_packets(packets, clean_query)

        logger.info("[Packetizer] Generated %d packets", len(validated_packets))
        return validated_packets

    except Exception as e:
        logger.error("[Packetizer Error]: %s", str(e))
        return [
            {"id": 1, "type": "market", "task": f"Analyze the market context of: {query}"},
            {"id": 2, "type": "financial", "task": f"Analyze the financial/business impact of: {query}"},
            {"id": 3, "type": "forecast", "task": f"Forecast future implications of: {query}"},
        ]