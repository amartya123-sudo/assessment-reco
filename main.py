import os
import settings
from prompt import system_prompt
from pprint import pprint
from pydantic import BaseModel
from typing import Union, List
from llama_index.core import load_index_from_storage, StorageContext, get_response_synthesizer
from llama_index.vector_stores.faiss import FaissVectorStore
from llama_index.core.retrievers import VectorIndexRetriever
from langchain.agents import create_agent
from langchain_openai import AzureChatOpenAI
from langchain.tools import tool
from dotenv import load_dotenv

load_dotenv()

class Recommendation(BaseModel):
    name: str
    url: str
    test_type: Union[str, List[str]]


class AgentResponse(BaseModel):
    reply: str
    recommendations: list[Recommendation]
    end_of_conversation: bool

@tool
def retrieval(query:str):
    """
    The SHL catalog retriever. Use it to look up assessments before making any recommendation or comparison
    Args:
        query: requirements for searching the catalog
    """
    vector_store = FaissVectorStore.from_persist_dir("./storage")
    storage_context = StorageContext.from_defaults(
        vector_store=vector_store, persist_dir="./storage"
    )
    index = load_index_from_storage(storage_context=storage_context)
    retriever = VectorIndexRetriever(index=index, similarity_top_k=20)
    nodes = retriever.retrieve(query)
    response = []
    for node in nodes:
        response.append(node.metadata)
    return response

model = AzureChatOpenAI(
    model='gpt-4o', 
    api_key=os.getenv('AZURE_API_KEY'),
    api_version=os.getenv('AZURE_VERSION'),
    azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT')
)


agent = create_agent(
    model = model,
    tools = [retrieval],
    system_prompt = system_prompt,
    response_format=AgentResponse
)