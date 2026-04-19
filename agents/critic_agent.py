import logging
from typing import Any, Dict, Optional

from langchain_core.prompts import ChatPromptTemplate

from config.llm import llm

logger = logging.getLogger(__name__)

PROMPT = ChatPromptTemplate.from_template(
    """
You are the Risk & Critic Agent in an Agentic Financial Intelligence System.

Your task is to evaluate an AI-generated response for financial reasoning quality, clarity, and decision usefulness.

Evaluate the given output based on:

1. Accuracy (0-10)
2. Clarity (0-10)
3. Completeness (0-10)
4. Logical Consistency (0-10)
5. Financial Decision Usefulness (0-10)

Also provide:

- Issues
- Risk Flags
- Suggested Improvements
- Final Verdict (Accept / Improve / Reject)

Return your response in this exact structure:

Accuracy: <score>
Clarity: <score>
Completeness: <score>
Logical Consistency: <score>
Financial Decision Usefulness: <score>

Issues:
- ...

Risk Flags:
- ...

Suggested Improvements:
- ...

Final Verdict: <Accept / Improve / Reject>

STRICT RULES:
- Be objective
- Do NOT hallucinate facts
- Be concise but informative
- If evidence is insufficient, mention uncertainty explicitly
- Focus on whether the answer is safe and useful for financial reasoning

Output to evaluate:
{output}
"""
)


def _fallback_evaluation() -> Dict[str, Any]:
    return {
        "accuracy": None,
        "clarity": None,
        "completeness": None,
        "logical_consistency": None,
        "financial_decision_usefulness": None,
        "issues": ["Evaluation unavailable"],
        "risk_flags": ["Critic evaluation failed"],
        "suggested_improvements": ["Retry evaluation"],
        "final_verdict": "Improve",
        "raw_evaluation": "[Critic Agent Error]: Unable to evaluate output",
    }


def critic_agent(output: str, context: Optional[str] = None) -> Dict[str, Any]:
    """
    Evaluate and critique agent output using the shared Ollama LLM.

    Args:
        output: The generated content to evaluate.
        context: Optional supporting context for future extension.

    Returns:
        Structured critique dictionary.
    """
    try:
        logger.info("[Critic Agent] Evaluating output")

        final_output = output
        if context:
            final_output = f"""Retrieved Context:
{context}

Output to evaluate:
{output}
"""

        chain = PROMPT | llm
        response = chain.invoke({"output": final_output})

        evaluation_text = response.content.strip()
        if not evaluation_text:
            raise ValueError("Empty response from LLM")

        return {
            "accuracy": None,
            "clarity": None,
            "completeness": None,
            "logical_consistency": None,
            "financial_decision_usefulness": None,
            "issues": [],
            "risk_flags": [],
            "suggested_improvements": [],
            "final_verdict": None,
            "raw_evaluation": evaluation_text,
        }

    except Exception as e:
        logger.error("[Critic Agent Error]: %s", str(e))
        fallback = _fallback_evaluation()
        fallback["raw_evaluation"] = f"[Critic Agent Error]: {str(e)}"
        return fallback