import logging
from typing import Optional

from langchain_core.prompts import ChatPromptTemplate

from config.llm import llm

logger = logging.getLogger(__name__)

PROMPT = ChatPromptTemplate.from_template(
    """
You are the Financial Analysis Agent in an Agentic Financial Intelligence System.

Your task is to deeply analyze the given financial, fintech, or market-related problem.

Provide output in the following structured format:

1. Key Factors:
- List the main drivers involved

2. Analysis:
- Explain cause-effect relationships
- Identify patterns, dependencies, and trade-offs
- Highlight financial or market mechanisms at work

3. Implications:
- What does this mean in real-world financial or business terms?
- Who or what is most affected?

4. Decision Insight:
- What should an analyst, investor, or strategist pay attention to?

5. Conclusion:
- Final analytical summary

STRICT RULES:
- Be precise and structured
- Avoid vague or generic statements
- Do not repeat information
- Keep reasoning clear and logical
- If uncertain, explicitly state assumptions
- Keep the answer useful for financial and market interpretation

Task:
{task}
"""
)


def analytical_agent(task: str, context: Optional[str] = None) -> str:
    """
    Perform structured analytical reasoning using the shared Ollama LLM.

    Args:
        task: Problem to analyze
        context: Optional supporting context for future RAG integration

    Returns:
        Structured analytical output
    """
    try:
        logger.info("[Analytical Agent] Processing task: %s", task)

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
        logger.error("[Analytical Agent Error]: %s", str(e))
        return f"[Analytical Agent Error]: {str(e)}"