import logging
from typing import Optional

from langchain_core.prompts import ChatPromptTemplate

from config.llm import llm

logger = logging.getLogger(__name__)

PROMPT = ChatPromptTemplate.from_template(
    """
You are the Forecasting Agent in an Agentic Financial Intelligence System.

Your task is to forecast future trends based on the given financial, fintech, or market-related problem.

Provide output in the following structured format:

1. Short-Term Outlook (1–2 years):
- Immediate developments

2. Mid-Term Outlook (3–5 years):
- Emerging trends

3. Long-Term Outlook (5–10 years):
- Structural or transformational changes

4. Key Drivers:
- Factors influencing these predictions

5. Risks & Uncertainties:
- What could go wrong?
- What assumptions are being made?

6. Strategic Takeaway:
- A concise forward-looking conclusion

STRICT RULES:
- Be realistic, not overly speculative
- Use logical reasoning
- Clearly separate stronger predictions from uncertain ones
- Avoid fake precision, unsupported numbers, or made-up facts
- If information is uncertain, explicitly say so
- Keep the answer useful for financial and market decision-making

Task:
{task}
"""
)


def prediction_agent(task: str, context: Optional[str] = None) -> str:
    """
    Generate structured future predictions using the shared Ollama LLM.

    Args:
        task: Prediction task to evaluate.
        context: Optional supporting context for future RAG integration.

    Returns:
        Structured prediction output.
    """
    try:
        logger.info("[Prediction Agent] Processing task: %s", task)

        final_task = task
        if context:
            final_task = f"""Retrieved Context:
{context}

Task:
{task}
"""

        chain = PROMPT | llm
        response = chain.invoke({"task": final_task})

        output = response.content.strip()

        if not output:
            raise ValueError("Empty response from LLM")

        return output

    except Exception as e:
        logger.error("[Prediction Agent Error]: %s", str(e))
        return f"[Prediction Agent Error]: {str(e)}"