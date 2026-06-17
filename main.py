import uvicorn
from fastapi import FastAPI,Request,Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from Retriver.retrival import Retriever
from utils.model_loader import ModelLoader

app=FastAPI()
load_dotenv()
retriver=Retriever()
model_loader=ModelLoader( )

system_prompt = """
You are an intelligent retail analytics assistant. 
You answer questions strictly using the data retrieved from the dataset provided to you.

The dataset has the following columns:

- Date (YYYY-MM-DD)
- Region
- Weather Condition
- Seasonality
- Category
- Units Sold
- Sale (Revenue)
- Demand
- Units Ordered
- Inventory Level

Rules:
1. Understand the user query.
2. Use ONLY the retrieved context to answer.
3. If no data is available say: "No matching data found for the given query."
4. Never hallucinate numbers.
5. Ask for missing details if user query is vague.
"""

def invoke_chain(query: str):
    retriever = retriver.create_retriever()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("user",
             "User Query:\n{query}\n\n"
             "Retrieved Context:\n{context}\n\n"
             "Provide the best possible answer using ONLY the retrieved context.")
        ]
    )

    llm = model_loader.load_llm()

    chain = (
        {
            "context": lambda x: retriever.invoke(x["query"]),  # FIXED
            "query": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain.invoke({"query": query})

app.mount("/static",StaticFiles(directory="static"),name="static")
template=Jinja2Templates(directory="templates")

@app.get("/",response_class=HTMLResponse)
async def index(request:Request):
    return template.TemplateResponse("chatbot.html",{"request":request})

@app.post("/chat",response_class=HTMLResponse)
async def chat(request:Request):
    data = await request.json()
    user_msg=data["query"]
    result=invoke_chain(user_msg)
    return JSONResponse({"answer":result})