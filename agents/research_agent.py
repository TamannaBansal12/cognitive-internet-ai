import logging
from typing import Optional

from langchain_core.prompts import ChatPromptTemplate

from config.llm import llm

logger = logging.getLogger(__name__)

PROMPT = ChatPromptTemplate.from_template(
    """
You are the Market Research Agent in an Agentic Financial Intelligence System.

Your task is to provide factual, well-structured research on the given financial, fintech, or market-related topic.

If retrieved evidence is provided, use it carefully and prioritize it.
If evidence is weak or incomplete, explicitly say so.

Structure your response as:

1. Market Context:
- Relevant sector or industry background

2. Key Facts:
- Verified factual points
- Prefer evidence-backed claims

3. Evidence-Based Insights:
- Insights grounded in the retrieved evidence
- Mention if evidence appears limited

4. Financial Relevance:
- Why this matters for financial, business, or market interpretation

5. Limitations:
- What remains uncertain or unsupported

STRICT RULES:
- Do NOT hallucinate statistics
- Do NOT invent sources
- If unsure, say "Data not available"
- Use retrieved evidence when available
- Be factual and structured

Task:
{task}
"""
)


def research_agent(task: str, context: Optional[str] = None) -> str:
    """
    Perform structured factual research using shared Ollama LLM.

    Args:
        task: Research task
        context: Optional retrieved evidence

    Returns:
        Structured research output
    """
    try:
        logger.info("[Research Agent] Processing task: %s", task)

        final_task = task
        if context:
            final_task = f"""Retrieved Evidence:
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
        logger.error("[Research Agent Error]: %s", str(e))
        return f"[Research Agent Error]: {str(e)}"