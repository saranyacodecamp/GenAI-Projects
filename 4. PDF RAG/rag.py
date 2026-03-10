import os
from dotenv import load_dotenv

#LOAD THE ENVIRONMENT VARIABLE
load_dotenv()
api_key = os.environ.get("GOOGLE_API_KEY")
print(api_key)

from langchain_community.document_loaders import WebBaseLoader
loader = WebBaseLoader(web_path="https://en.wikipedia.org/wiki/Artificial_intelligence")
data = loader.load()

from langchain_text_splitters import RecursiveCharacterTextSplitter
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
chunks= text_splitter.split_documents(data)
print(chunks[0])

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

embeddings_wrapper = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = FAISS.from_documents(chunks, embeddings_wrapper)

retriever = vectorstore.as_retriever()

from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

from langchain_core.prompts import ChatPromptTemplate
template = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the question. 
If you don't know the answer, just say that you don't know. 
Use three sentences maximum and keep the answer concise.

Question: {question} 
Context: {context} 

Answer:"""

prompt = ChatPromptTemplate.from_template(template)

from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def format_doc(doc):
    return "\n".join(doc.page_content for doc in doc)

rag_chain = ({"context": retriever |format_doc, "question": RunnablePassthrough()} | prompt | llm | StrOutputParser())

response = rag_chain.invoke("What are the ways of evaluating ai?")

print(response)