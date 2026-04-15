from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from typing import List, Dict, Any
import json
import re

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

PROMPT = ChatPromptTemplate.from_template("""
Break query into 3-5 tasks.
Return JSON list with id, type, task.

Query: {query}
""")

def packetize(query: str) -> List[Dict[str, Any]]:
    chain = PROMPT | llm
    response = chain.invoke({"query": query})

    try:
        return json.loads(response.content)
    except:
        return [{"id": 1, "type": "general", "task": query}]
