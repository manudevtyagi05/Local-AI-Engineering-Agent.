"""API END POINTS"""

import time
from typing import List, Optional
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import HumanMessage

from src.agent.workflow import agent_app

app = FastAPI(
    title="Local AI Agent (OpenAI Compatible)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- OpenAI Compatible Schemas ---
class Message(BaseModel):
    """Represents a single message in the chat history."""

    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    """Represents the OpenAI-compatible request payload."""

    model: str = "local-agent"
    messages: List[Message]
    temperature: Optional[float] = 0.7


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """Disguises our LangGraph agent as an OpenAI endpoint."""

    # 1. Extract the last user message from the IDE's payload
    user_query = request.messages[-1].content
    print(f"\n📡 VS Code sent: '{user_query}'")

    try:
        # 2. Feed it into our LangGraph loop
        initial_state = {"messages": [HumanMessage(content=user_query)]}
        final_state = agent_app.invoke(initial_state)
        answer = final_state["messages"][-1].content

        # 3. Package the answer back into the strict OpenAI format
        return {
            "id": "chatcmpl-local",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": answer,
                    },
                    "finish_reason": "stop",
                }
            ],
        }

    except Exception as e:
        print(f"❌ API Execution Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e)) from e


if __name__ == "__main__":
    print("🚀 Starting Local OpenAI-Compatible API on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
