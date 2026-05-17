from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from main import agent


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]


class Recommendation(BaseModel):
    name: str
    url: str
    test_type: str | list[str]


class ChatResponse(BaseModel):
    reply: str
    recommendations: list[Recommendation]
    end_of_conversation: bool


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Loading SHL agent...")

    app.state.agent = agent

    yield

    print("Shutting down...")


app = FastAPI(
    title="SHL Assessment Advisor",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
def health():

    return {
        "status": "ok"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    result = app.state.agent.invoke(
        {
            "messages": [
                msg.model_dump()
                for msg in request.messages
            ]
        }
    )

    output = result["structured_response"]

    return ChatResponse(
        reply=output.reply,
        recommendations=output.recommendations,
        end_of_conversation=output.end_of_conversation
    )