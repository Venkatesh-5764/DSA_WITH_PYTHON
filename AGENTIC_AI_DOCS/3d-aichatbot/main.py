import json
import os

import httpx
from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


app = FastAPI(title="3D Mistral AI Chatbot")

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

MODEL = os.getenv("OLLAMA_MODEL", "mistral:7b")


class Message(BaseModel):
    role: str
    content: str = Field(min_length=1, max_length=10000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=21)


app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


@app.get("/")
async def home():
    return FileResponse("static/index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "model": MODEL}


@app.post("/chat")
async def chat(request: ChatRequest):

    for message in request.messages:
        if message.role not in ("user", "assistant"):
            return {"error": "Invalid message role"}

    if request.messages[-1].role != "user":
        return {"error": "Last message must be from user"}

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful AI assistant. "
                "Explain concepts clearly and use examples."
            )
        }
    ]

    messages.extend(
        message.model_dump()
        for message in request.messages
    )

    async def generate():

        payload = {
            "model": MODEL,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": 0.7,
                "num_predict": 512
            }
        }

        try:
            timeout = httpx.Timeout(
                connect=10.0,
                read=180.0,
                write=30.0,
                pool=10.0
            )

            async with httpx.AsyncClient(
                timeout=timeout
            ) as client:

                async with client.stream(
                    "POST",
                    f"{OLLAMA_URL}/api/chat",
                    json=payload
                ) as response:

                    response.raise_for_status()

                    async for line in response.aiter_lines():

                        if not line:
                            continue

                        data = json.loads(line)

                        if "error" in data:
                            yield "\n[Model error: " + data["error"] + "]"
                            return

                        content = data.get(
                            "message", {}
                        ).get("content", "")

                        if content:
                            yield content

                        if data.get("done"):
                            break

        except httpx.ConnectError:
            yield "\n[Error: Cannot connect to Ollama.]"

        except httpx.HTTPStatusError as exc:
            yield (
                "\n[Ollama returned HTTP "
                + str(exc.response.status_code)
                + "]"
            )

        except (httpx.TimeoutException, httpx.RemoteProtocolError):
            yield "\n[Error: Ollama timed out or disconnected.]"

        except (json.JSONDecodeError, KeyError):
            yield "\n[Error: Invalid response from Ollama.]"

    return StreamingResponse(
        generate(),
        media_type="text/plain; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "X-Content-Type-Options": "nosniff"
        }
    )