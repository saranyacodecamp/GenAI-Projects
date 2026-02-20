import os
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ.get("GROQ_API_KEY")
print(api_key)

# ----------------------------------------
# 1. Setup LLM 
# ----------------------------------------
llm = ChatGroq(
    model="qwen/qwen3-32b",
    temperature=0,
)

# ----------------------------------------
# 2. Define State
# ----------------------------------------

from typing_extensions import TypedDict
class State(TypedDict):
    medical_note: str
    simplified_note: str

from langgraph.graph import StateGraph, START, END
workflow = StateGraph(State)

# ----------------------------------------
# 3. Define Tools
# ----------------------------------------

from langchain_core.prompts import ChatPromptTemplate

def simplify_medical_notes(state: State) -> State:
    '''Tool to simplify medical notes into patient-friendly language.'''

    prompt = ChatPromptTemplate.from_template(
        "Rewrite the medical note in plain English for a patient." \
        "Rules: 'Do NOT give medical advice, Do NOT change meaning, Answer directly. Do not include thinking steps or <think> tags'" \
        "medical_note: {note}" \
        "Simplified version:"
    )
    chain = prompt|llm
    simplified_note = chain.invoke({"note": state["medical_note"]})
    return State(medical_note=state["medical_note"], simplified_note=simplified_note)

workflow.add_node("Simplify_notes", simplify_medical_notes)
workflow.add_edge(START, "Simplify_notes")
workflow.add_edge("Simplify_notes", END)        

app = workflow.compile()

def run_agent(medical_note: str):
    results = app.invoke({"medical_note": medical_note})
    import re
    raw_text = results["simplified_note"].content
    clean_text = re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL).strip()

    return clean_text
