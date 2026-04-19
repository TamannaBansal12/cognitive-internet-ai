import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

AGENT_CAPABILITIES = {
    "research_agent": [
        "what",
        "who",
        "when",
        "where",
        "facts",
        "fact",
        "data",
        "information",
        "history",
        "background",
        "evidence",
        "research",
        "market context",
        "industry background",
        "regulation",
        "regulatory",
    ],
    "analytical_agent": [
        "analyze",
        "analysis",
        "impact",
        "effect",
        "compare",
        "comparison",
        "tradeoff",
        "trade-off",
        "reason",
        "cause",
        "relationship",
        "dependency",
        "evaluate",
        "financial impact",
        "business impact",
        "profitability",
        "valuation",
        "revenue",
        "margin",
    ],
    "prediction_agent": [
        "predict",
        "prediction",
        "future",
        "trend",
        "forecast",
        "outlook",
        "scenario",
        "projection",
        "growth",
        "long-term",
        "short-term",
        "mid-term",
    ],
    "critic_agent": [
        "validate",
        "critique",
        "critic",
        "review",
        "verify",
        "check",
        "audit",
        "judge",
        "assess",
        "risk",
        "uncertainty",
        "limitation",
        "compliance",
    ],
}

TYPE_TO_AGENTS = {
    "market": ["research_agent", "analytical_agent"],
    "financial": ["analytical_agent"],
    "forecast": ["prediction_agent", "analytical_agent"],
    "risk": ["critic_agent", "analytical_agent"],
    "regulatory": ["research_agent", "critic_agent"],
    "general": ["research_agent"],
}


def score_agent(task: str, keywords: List[str]) -> int:
    """
    Score an agent against a task based on keyword overlap.
    """
    score = 0
    for keyword in keywords:
        if keyword in task:
            score += 1
    return score


def route(packet: Dict) -> List[str]:
    """
    Route a cognitive packet to the most relevant financial agent(s).

    Routing logic:
    1. Start with packet type based routing
    2. Add keyword-based relevance scoring
    3. Support multi-agent routing
    4. Fallback safely to research_agent
    """
    try:
        task = str(packet.get("task", "")).strip().lower()
        packet_type = str(packet.get("type", "general")).strip().lower()

        if not task:
            logger.warning("[Router] Empty task received, using research_agent fallback")
            return ["research_agent"]

        selected_agents = set(TYPE_TO_AGENTS.get(packet_type, ["research_agent"]))

        scores = {
            agent_name: score_agent(task, keywords)
            for agent_name, keywords in AGENT_CAPABILITIES.items()
        }

        max_score = max(scores.values()) if scores else 0

        if max_score > 0:
            for agent_name, score in scores.items():
                if score == max_score:
                    selected_agents.add(agent_name)

        final_agents = list(selected_agents)

        if not final_agents:
            final_agents = ["research_agent"]

        logger.info(
            "[Router] packet_type=%s | task=%s | selected_agents=%s | scores=%s",
            packet_type,
            task,
            final_agents,
            scores,
        )

        return final_agents

    except Exception as e:
        logger.error("[Router Error]: %s", str(e))
        return ["research_agent"]