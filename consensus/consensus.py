import logging
from typing import Any, Dict, List

from config.llm import llm

logger = logging.getLogger(__name__)


def simple_rank(outputs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Rank outputs using simple heuristics:
    1. successful status first
    2. non-empty output first
    3. longer structured outputs preferred
    """
    def rank_key(item: Dict[str, Any]):
        status_success = item.get("status", "success") == "success"
        output_text = str(item.get("output", "")).strip()
        has_output = bool(output_text)
        output_length = len(output_text)
        return (status_success, has_output, output_length)

    return sorted(outputs, key=rank_key, reverse=True)


def _safe_flatten(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Flatten graph results into a uniform list of agent outputs.
    """
    flattened: List[Dict[str, Any]] = []

    for result in results:
        packet_id = result.get("packet_id")
        task = result.get("task", "")
        outputs = result.get("outputs", [])

        if not isinstance(outputs, list):
            continue

        for output_item in outputs:
            if not isinstance(output_item, dict):
                continue

            flattened.append(
                {
                    "packet_id": packet_id,
                    "task": task,
                    "agent": output_item.get("agent", "unknown_agent"),
                    "output": output_item.get("output", ""),
                    "status": output_item.get("status", "success"),
                }
            )

    return flattened


def _format_candidates(outputs: List[Dict[str, Any]]) -> str:
    """
    Format top outputs for consensus prompt.
    """
    blocks = []

    for idx, item in enumerate(outputs, start=1):
        blocks.append(
            f"""Candidate {idx}
Agent: {item.get("agent", "unknown_agent")}
Packet ID: {item.get("packet_id", "unknown")}
Task: {item.get("task", "")}
Output:
{item.get("output", "")}
"""
        )

    return "\n\n".join(blocks)


def llm_consensus(outputs: List[Dict[str, Any]]) -> str:
    """
    Use the shared Ollama LLM to synthesize the best final answer
    from top candidate agent outputs.
    """
    if not outputs:
        return "No valid outputs available for consensus."

    combined = _format_candidates(outputs)

    prompt = f"""
You are the Consensus Engine in an Agentic Financial Intelligence System.

Your job is to combine multiple specialist-agent outputs into one final, decision-oriented response.

Return the answer in this exact format:

Executive Summary:
- A concise overall answer

Key Drivers:
- Main financial, market, or business drivers

Risks / Uncertainties:
- Main uncertainties, assumptions, or caution points

Confidence:
- High / Medium / Low

STRICT RULES:
- Prefer factual, clear, and useful content
- Do not mention candidate numbers
- Do not mention internal agent names unless absolutely needed
- Do not invent new facts
- If outputs conflict, choose the most cautious and best-supported interpretation
- Keep the result suitable for a financial intelligence dashboard

Candidate Outputs:
{combined}

Return ONLY the final answer in the required format.
"""

    try:
        response = llm.invoke(prompt)
        final_text = response.content.strip()

        if not final_text:
            raise ValueError("Empty consensus response from LLM")

        return final_text

    except Exception as e:
        logger.error("[Consensus Error]: %s", str(e))
        return str(outputs[0].get("output", "Consensus generation failed."))


def consensus(results: List[Dict[str, Any]]) -> str:
    """
    Final consensus pipeline:
    1. flatten outputs
    2. rank them
    3. select top candidates
    4. run LLM-based consensus
    5. fallback safely if needed
    """
    try:
        if not results:
            logger.warning("[Consensus] No results received")
            return "No result"

        all_outputs = _safe_flatten(results)

        if not all_outputs:
            logger.warning("[Consensus] No valid outputs found after flattening")
            return "No valid outputs"

        ranked_outputs = simple_rank(all_outputs)
        top_outputs = ranked_outputs[:3]

        logger.info(
            "[Consensus] Running consensus on %d candidate outputs",
            len(top_outputs),
        )

        return llm_consensus(top_outputs)

    except Exception as e:
        logger.error("[Consensus Pipeline Error]: %s", str(e))
        return f"Consensus pipeline failed: {str(e)}"