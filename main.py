import json
import time
import logging
from typing import Dict, Any

from graph.langgraph_pipeline import run_langgraph_pipeline

# -----------------------------------
# Logging
# -----------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


# -----------------------------------
# Main Runner
# -----------------------------------
def run(query: str) -> Dict[str, Any]:
    """
    Run the Agentic GenAI Financial Intelligence System.

    LangGraph Pipeline Handles:
    - packetization
    - routing
    - multi-agent execution
    - fallback logic
    - consensus synthesis
    - memory storage
    """

    start_time = time.time()

    try:
        clean_query = str(query).strip()

        if not clean_query:
            raise ValueError("Query cannot be empty")

        logger.info("[Main] Starting LangGraph pipeline")

        result_state = run_langgraph_pipeline(clean_query)

        runtime = round(time.time() - start_time, 2)

        logger.info(
            "[Main] Pipeline completed successfully | runtime=%ss",
            runtime,
        )

        return {
            "project": "Agentic GenAI Financial Intelligence System",
            "query": result_state.get("query"),
            "packets": result_state.get("packets", []),
            "results": result_state.get("results", []),
            "final_answer": result_state.get("final_answer", ""),
            "logs": result_state.get("logs", []),
            "status": result_state.get("status", "unknown"),
            "confidence": result_state.get("confidence", "Low"),
            "runtime_seconds": runtime,
        }

    except Exception as e:
        runtime = round(time.time() - start_time, 2)

        logger.error(
            "[Main Error] runtime=%ss | error=%s",
            runtime,
            str(e),
        )

        return {
            "project": "Agentic GenAI Financial Intelligence System",
            "query": query,
            "packets": [],
            "results": [],
            "final_answer": f"[Main Error]: {str(e)}",
            "logs": [f"[Main Error] {str(e)}"],
            "status": "failed",
            "confidence": "Low",
            "runtime_seconds": runtime,
        }


# -----------------------------------
# CLI Demo Mode
# -----------------------------------
if __name__ == "__main__":
    print("\n🏦 Agentic GenAI Financial Intelligence System\n")

    demo_query = (
        "How will AI adoption affect banking stocks, "
        "fintech lenders, and public market valuations "
        "over the next 5 years?"
    )

    output = run(demo_query)

    print("FINAL OUTPUT:\n")
    print(json.dumps(output, indent=2, default=str))