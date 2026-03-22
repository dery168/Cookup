from __future__ import annotations

import os
from typing import Any

import google.generativeai as genai


def _to_gemini_history(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    history: list[dict[str, Any]] = []
    for item in messages:
        role = "model" if item["role"] == "assistant" else "user"
        history.append({"role": role, "parts": [item["content"]]})
    return history


def _system_prompt() -> str:
    return (
        "You are a practical recipe assistant. "
        "Given available ingredients, suggest realistic recipes with short steps. "
        "If ingredients are limited, suggest substitutions. "
        "Ask a brief follow-up question when useful. "
        "Keep answers concise and friendly."
    )


def generate_recipe_reply(messages: list[dict[str, Any]]) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing")

    model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name=model_name, system_instruction=_system_prompt())

    if not messages:
        raise ValueError("No messages provided")

    history = _to_gemini_history(messages[:-1])
    last_user_message = messages[-1]["content"]

    chat = model.start_chat(history=history)
    response = chat.send_message(last_user_message)

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response.text.strip()
