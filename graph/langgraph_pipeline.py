from typing import Any, Dict, List, TypedDict
import logging

from langgraph.graph import StateGraph, END

from packetizer.packetizer import packetize
from graph.graph import process_packets
from consensus.consensus import consensus
from memory.memory import store

logger = logging.getLogger(__name__)


class CognitiveState(TypedDict, total=False):
    query: str
    packets: List[Dict[str, Any]]
    results: List[Dict[str, Any]]
    final_answer: str
    logs: List[str]
    status: str
    confidence: str


def estimate_confidence(results: List[Dict[str, Any]]) -> str:
    """
    Estimate confidence level from execution results.
    """
    if not results:
        return "Low"

    total_outputs = 0
    successful_outputs = 0
    fallback_used = False

    for result in results:
        if result.get("fallback_used"):
            fallback_used = True

        for output in result.get("outputs", []):
            total_outputs += 1
            if output.get("status") == "success":
                successful_outputs += 1

    if total_outputs == 0:
        return "Low"

    success_ratio = successful_outputs / total_outputs

    if success_ratio >= 0.8 and not fallback_used:
        return "High"
    if success_ratio >= 0.5:
        return "Medium"
    return "Low"


def packetizer_node(state: CognitiveState) -> CognitiveState:
    query = state.get("query", "").strip()
    packets = packetize(query)

    logs = state.get("logs", [])
    logs.append(f"[Packetizer] Generated {len(packets)} packets")

    for packet in packets:
        logs.append(
            f"[Packetizer] Packet {packet.get('id')} | type={packet.get('type')} | task={packet.get('task')}"
        )

    return {
        **state,
        "packets": packets,
        "logs": logs,
    }


def execution_node(state: CognitiveState) -> CognitiveState:
    packets = state.get("packets", [])
    results = process_packets(packets)

    logs = state.get("logs", [])
    logs.append(f"[Execution] Processed {len(results)} packets through routed agents")

    for result in results:
        packet_id = result.get("packet_id")
        packet_type = result.get("packet_type", "general")
        agents_used = result.get("agents_used", [])
        packet_status = result.get("status", "unknown")
        fallback_used = result.get("fallback_used", False)

        logs.append(
            f"[Execution] Packet {packet_id} | type={packet_type} | agents={agents_used} | status={packet_status} | fallback={fallback_used}"
        )

        for output in result.get("outputs", []):
            logs.append(
                f"[Agent] packet={packet_id} | agent={output.get('agent')} | status={output.get('status')} | latency={output.get('latency')}"
            )

    return {
        **state,
        "results": results,
        "logs": logs,
    }


def consensus_node(state: CognitiveState) -> CognitiveState:
    results = state.get("results", [])
    final_answer = consensus(results)
    confidence = estimate_confidence(results)

    logs = state.get("logs", [])
    logs.append(f"[Consensus] Final answer generated | confidence={confidence}")

    return {
        **state,
        "final_answer": final_answer,
        "confidence": confidence,
        "logs": logs,
    }


def memory_node(state: CognitiveState) -> CognitiveState:
    query = state.get("query", "")
    final_answer = state.get("final_answer", "")
    packets = state.get("packets", [])
    results = state.get("results", [])
    confidence = state.get("confidence", "Low")

    metadata = {
        "num_packets": len(packets),
        "num_results": len(results),
        "packets": packets,
        "results": results,
        "confidence": confidence,
    }

    store(query, final_answer, metadata=metadata)

    logs = state.get("logs", [])
    logs.append("[Memory] Run stored successfully")

    return {
        **state,
        "logs": logs,
        "status": "success",
    }


def build_cognitive_graph():
    builder = StateGraph(CognitiveState)

    builder.add_node("packetizer", packetizer_node)
    builder.add_node("execution", execution_node)
    builder.add_node("consensus", consensus_node)
    builder.add_node("memory", memory_node)

    builder.set_entry_point("packetizer")
    builder.add_edge("packetizer", "execution")
    builder.add_edge("execution", "consensus")
    builder.add_edge("consensus", "memory")
    builder.add_edge("memory", END)

    return builder.compile()


graph_app = build_cognitive_graph()


def run_langgraph_pipeline(query: str) -> CognitiveState:
    initial_state: CognitiveState = {
        "query": query,
        "packets": [],
        "results": [],
        "final_answer": "",
        "logs": [],
        "status": "running",
        "confidence": "Low",
    }

    try:
        return graph_app.invoke(initial_state)
    except Exception as e:
        logger.error("[LangGraph Pipeline Error]: %s", str(e))
        return {
            "query": query,
            "packets": [],
            "results": [],
            "final_answer": f"[Pipeline Error]: {str(e)}",
            "logs": [f"[Pipeline Error] {str(e)}"],
            "status": "failed",
            "confidence": "Low",
        }