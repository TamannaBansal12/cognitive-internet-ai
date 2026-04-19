import logging
import time
from typing import Any, Dict, Callable, Optional

from agents.research_agent import research_agent
from agents.analytical_agent import analytical_agent
from agents.prediction_agent import prediction_agent
from agents.critic_agent import critic_agent
from retrieval.retriever import retrieve_context

logger = logging.getLogger(__name__)

AGENT_REGISTRY: Dict[str, Callable[..., Any]] = {
    "research_agent": research_agent,
    "analytical_agent": analytical_agent,
    "prediction_agent": prediction_agent,
    "critic_agent": critic_agent,
}


def _resolve_context(agent_name: str, task: str, context: Optional[str] = None) -> Optional[str]:
    """
    Automatically fetch retrieval context for research agent if not provided.
    """
    if context:
        return context

    if agent_name == "research_agent":
        return retrieve_context(task)

    return None


def _run_agent_function(
    agent_fn: Callable[..., Any],
    task: str,
    context: Optional[str] = None,
) -> Any:
    if context:
        return agent_fn(task, context=context)
    return agent_fn(task)


def execute_agent(
    agent_name: str,
    task: str,
    context: Optional[str] = None,
) -> Any:
    """
    Execute an agent dynamically from registry.

    Args:
        agent_name: Name of registered agent
        task: Task to process
        context: Optional retrieval / memory context

    Returns:
        Agent output (str or dict)
    """
    start_time = time.time()

    try:
        agent_name = str(agent_name).strip()

        if not agent_name:
            raise ValueError("Empty agent name")

        agent_fn = AGENT_REGISTRY.get(agent_name)

        if not agent_fn:
            logger.warning("[Executor] Unknown agent requested: %s", agent_name)
            return f"[Executor Error]: Unknown agent '{agent_name}'"

        resolved_context = _resolve_context(agent_name, task, context)

        logger.info("[Executor] Running agent=%s", agent_name)

        result = _run_agent_function(
            agent_fn=agent_fn,
            task=task,
            context=resolved_context,
        )

        runtime = round(time.time() - start_time, 3)

        logger.info(
            "[Executor] Completed agent=%s | runtime=%ss",
            agent_name,
            runtime,
        )

        return result

    except Exception as e:
        runtime = round(time.time() - start_time, 3)

        logger.error(
            "[Executor Error] agent=%s | runtime=%ss | error=%s",
            agent_name,
            runtime,
            str(e),
        )

        return f"[Executor Error] {agent_name} failed: {str(e)}"


def list_available_agents() -> list:
    return list(AGENT_REGISTRY.keys())