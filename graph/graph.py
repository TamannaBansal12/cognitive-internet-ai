import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List

from cognitive_router.router import route
from utils.helpers import execute_agent

logger = logging.getLogger(__name__)

FALLBACK_AGENT_MAP = {
    "prediction_agent": "research_agent",
    "analytical_agent": "research_agent",
    "critic_agent": "analytical_agent",
    "research_agent": None,
}


def run_agent(agent: str, task: str) -> Dict[str, Any]:
    """
    Execute a single agent with timing, structured status, and safe error handling.
    """
    start_time = time.time()

    try:
        logger.info("[Graph] Running agent=%s | task=%s", agent, task)
        output = execute_agent(agent, task)

        if isinstance(output, str) and "[Error]" in output:
            raise ValueError(output)

        status = "success"

    except Exception as e:
        logger.error("[Graph] Agent failed | agent=%s | error=%s", agent, str(e))
        output = f"Error: {str(e)}"
        status = "failed"

    latency = round(time.time() - start_time, 3)

    return {
        "agent": agent,
        "output": output,
        "status": status,
        "latency": latency,
    }


def run_fallback_agent(primary_agent: str, task: str) -> Dict[str, Any]:
    """
    Run fallback agent when the primary agent fails.
    """
    fallback_agent = FALLBACK_AGENT_MAP.get(primary_agent)

    if not fallback_agent:
        return {
            "agent": f"{primary_agent}_fallback",
            "output": "No fallback agent configured.",
            "status": "failed",
            "latency": None,
            "fallback_used": False,
            "fallback_from": primary_agent,
        }

    start_time = time.time()

    try:
        logger.info(
            "[Graph] Running fallback agent=%s for failed agent=%s | task=%s",
            fallback_agent,
            primary_agent,
            task,
        )
        output = execute_agent(fallback_agent, task)

        if isinstance(output, str) and "[Error]" in output:
            raise ValueError(output)

        status = "success"

    except Exception as e:
        logger.error(
            "[Graph] Fallback failed | fallback_agent=%s | primary_agent=%s | error=%s",
            fallback_agent,
            primary_agent,
            str(e),
        )
        output = f"Fallback Error: {str(e)}"
        status = "failed"

    latency = round(time.time() - start_time, 3)

    return {
        "agent": fallback_agent,
        "output": output,
        "status": status,
        "latency": latency,
        "fallback_used": True,
        "fallback_from": primary_agent,
    }


def process_packets(packets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Core execution engine with per-packet routing and parallel agent execution.

    Flow:
    1. take cognitive packets
    2. route each packet to the best agent(s)
    3. execute selected agents in parallel
    4. apply fallback logic if agents fail
    5. collect structured outputs for explainability and consensus
    """
    all_results: List[Dict[str, Any]] = []

    if not packets:
        logger.warning("[Graph] No packets received for processing")
        return all_results

    for packet in packets:
        packet_id = packet.get("id", 0)
        packet_type = packet.get("type", "general")
        task = str(packet.get("task", "")).strip()

        if not task:
            logger.warning("[Graph] Empty task for packet_id=%s, skipping", packet_id)
            all_results.append(
                {
                    "packet_id": packet_id,
                    "packet_type": packet_type,
                    "task": task,
                    "agents_used": [],
                    "num_agents": 0,
                    "outputs": [],
                    "status": "skipped",
                }
            )
            continue

        try:
            agents = route(packet)
        except Exception as e:
            logger.error(
                "[Graph] Routing failed for packet_id=%s | error=%s",
                packet_id,
                str(e),
            )
            agents = ["research_agent"]

        if not agents:
            logger.warning(
                "[Graph] No agents selected for packet_id=%s, using fallback",
                packet_id,
            )
            agents = ["research_agent"]

        agent_outputs: List[Dict[str, Any]] = []

        max_workers = max(1, len(agents))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_agent = {
                executor.submit(run_agent, agent, task): agent
                for agent in agents
            }

            for future in as_completed(future_to_agent):
                agent = future_to_agent[future]

                try:
                    result = future.result()
                    agent_outputs.append(result)

                    if result.get("status") == "failed":
                        fallback_result = run_fallback_agent(agent, task)
                        agent_outputs.append(fallback_result)

                except Exception as e:
                    logger.error(
                        "[Graph] Future failed unexpectedly | packet_id=%s | agent=%s | error=%s",
                        packet_id,
                        agent,
                        str(e),
                    )
                    failed_result = {
                        "agent": agent,
                        "output": f"Unexpected execution failure: {str(e)}",
                        "status": "failed",
                        "latency": None,
                    }
                    agent_outputs.append(failed_result)

                    fallback_result = run_fallback_agent(agent, task)
                    agent_outputs.append(fallback_result)

        overall_status = (
            "success"
            if any(output.get("status") == "success" for output in agent_outputs)
            else "failed"
        )

        fallback_used = any(output.get("fallback_used") for output in agent_outputs)

        all_results.append(
            {
                "packet_id": packet_id,
                "packet_type": packet_type,
                "task": task,
                "agents_used": agents,
                "num_agents": len(agents),
                "outputs": agent_outputs,
                "status": overall_status,
                "fallback_used": fallback_used,
            }
        )

    logger.info("[Graph] Completed processing %d packets", len(all_results))
    return all_results