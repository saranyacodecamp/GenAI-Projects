import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ.get("GOOGLE_API_KEY")
print(api_key)


from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

from typing_extensions import TypedDict
class State(TypedDict):
    application: str
    role: str
    experience: str
    skill_match: str
    response: str

from langgraph.graph import StateGraph, START, END
workflow = StateGraph(State)

from langchain_core.prompts import ChatPromptTemplate

def categorize_experience(state:State) -> State:
    '''
    Docstring for categorize_experience
    
    :param state: take the application and categorize based on experience level
    :type state: State
    :return: update the state with experience level
    :rtype: State
    '''
    prompt = ChatPromptTemplate.from_template(
        "Based on the following job application, categorize the candidate as 'Entry-Level', 'Mid-Level' or 'Senior-Level'" \
        "Result should only contain 'Entry-Level', 'Mid-Level' or 'Senior-Level'" \
        "No other response" \
        "application: {application}  "
    )
    chain = prompt|llm
    experience_level = chain.invoke({"application": state["application"]}).content
    print(experience_level)
    return {"experience": experience_level}


def assess_skillset(state:State) -> State:
    '''
    Docstring for assess_skillset
    
    :param state: for the position of python developer, asses the skills of the job_application
    :type state: State
    :return: 'Match' or 'No-Match'
    :rtype: State
    '''
    prompt = ChatPromptTemplate.from_template(
        "Based on the following role, assess the skills of the application and return 'Match' or 'No-Match'" \
        "Result should only contain 'Match' or 'No-Match'" \
        "No other response"
        "application :{application}"
        "role:{role}"

    )
    chain = prompt|llm
    skill_match = chain.invoke({"application":state["application"], "role": state["role"]}).content
    return {"skill_match": skill_match}

def schedule_hr_interview(state:State) -> State:
    '''
    Docstring for schedule_hr_interview
    
    :param state: schedule the hr interview if skill set match
    :type state: State
    :return: Description
    :rtype: State
    '''
    print("Skill set matched. Scheduling for HR interview")
    return {"response":"Scheduled for HR interview"}

def escalate_to_recruiter(state:State) -> State:
    '''
    Docstring for escalate_to_recruiter
    
    :param state: Senior candidate, escalate to recruiter if skills unmatched
    :type state: State
    :return: Description
    :rtype: State
    '''
    print("Candidate has senior-level experience but doesnt match skills, escalating to recruiter")
    return {"response":"Candidate has senior-level experience but doesnt match skills, escalating to recruiter"}

def reject_application(state:State) -> State:
    print("Sending Rejection Mail")
    return {"response":"Candidate doesn't meet JD and has been rejected"}

def route_app(state:State) -> str:
    if (state["skill_match"] == "Match"):
        return "schedule_hr_interview"
    elif (state["experience"] == "Senior-Level"):
        return "escalate_to_recruiter"
    else:
        return "reject_application"
    

workflow.add_node("categorize_experience",categorize_experience)
workflow.add_node("assess_skillset",assess_skillset)
workflow.add_node("schedule_hr_interview", schedule_hr_interview)
workflow.add_node("escalate_to_recruiter", escalate_to_recruiter)
workflow.add_node("reject_application", reject_application)
workflow.add_edge(START, "categorize_experience")
workflow.add_edge("categorize_experience", "assess_skillset")
workflow.add_conditional_edges("assess_skillset", route_app)
workflow.add_edge("schedule_hr_interview", END)
workflow.add_edge("escalate_to_recruiter", END)
workflow.add_edge("reject_application", END)

app = workflow.compile()

def application_process(application:str, role:str) -> dict:
    results = app.invoke({"application":application,"role":role})
    print("\n\n")
    return {"application": results["application"],
            "Experience": results["experience"],
            "Skill_Match": results["skill_match"],
            "Response": results["response"]}

application_text = "I have experience in C Programming"
role = "Java Developer"
print(application_process(application_text,role))

