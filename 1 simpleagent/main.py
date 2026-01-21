from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_agent


load_dotenv()

class OutputResponse(BaseModel):
    topic: str
    summary: str
    sources: list[str]
    tool_used: list[str]



llm = ChatOpenAI(model_name="gpt-4o-mini")

parser = PydanticOutputParser(pydantic_object=OutputResponse)

prompt = ChatPromptTemplate.from_messages([
    ("system", 
     "You are a research assistant.\n"
     "Answer the query using structured format.\n"
     "{format_instructions}"
    ),
    ("human", "{query}")
])

prompt = prompt.partial(format_instructions=parser.get_format_instructions())

chain = prompt | llm | parser

response = chain.invoke({
    "query": "Write a research paper on the impact of climate change on marine biodiversity."
})

print(response)


