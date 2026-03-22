from __future__ import annotations

from flask import Blueprint, jsonify, request

from services.db import (
    add_message,
    conversation_exists,
    create_conversation,
    get_messages,
)
from services.gemini_client import generate_recipe_reply

chat_bp = Blueprint("chat", __name__)

MAX_MESSAGE_LENGTH = 2000


def _error(message: str, status_code: int):
    return jsonify({"error": message}), status_code


def _normalize_ingredients(raw: str) -> list[str]:
    cleaned = [part.strip() for part in raw.replace("\n", ",").split(",")]
    return [item for item in cleaned if item]


@chat_bp.post("/api/recipe/start")
def start_recipe_chat():
    payload = request.get_json(silent=True) or {}
    ingredients_raw = str(payload.get("ingredients", "")).strip()

    ingredients = _normalize_ingredients(ingredients_raw)
    if not ingredients:
        return _error("Please provide at least one ingredient.", 400)

    user_prompt = (
        "I have these ingredients: "
        + ", ".join(ingredients)
        + ". Suggest one or more recipes I can make. "
        "For each recipe include: name, why it fits, and short step-by-step instructions."
    )

    if len(user_prompt) > MAX_MESSAGE_LENGTH:
        return _error("Ingredient input is too long.", 400)

    conversation_id = create_conversation()
    add_message(conversation_id, "user", user_prompt)

    try:
        history = get_messages(conversation_id)
        assistant_reply = generate_recipe_reply(history)
    except Exception as exc:
        return _error(f"Failed to get recipe suggestion: {exc}", 502)

    add_message(conversation_id, "assistant", assistant_reply)

    return jsonify(
        {
            "conversation_id": conversation_id,
            "assistant_message": assistant_reply,
            "ingredients": ingredients,
        }
    )


@chat_bp.post("/api/chat/message")
def continue_chat():
    payload = request.get_json(silent=True) or {}
    conversation_id = payload.get("conversation_id")
    message = str(payload.get("message", "")).strip()

    if not isinstance(conversation_id, int):
        return _error("conversation_id must be an integer.", 400)

    if not conversation_exists(conversation_id):
        return _error("Conversation not found.", 404)

    if not message:
        return _error("Message is required.", 400)

    if len(message) > MAX_MESSAGE_LENGTH:
        return _error("Message is too long.", 400)

    add_message(conversation_id, "user", message)

    try:
        history = get_messages(conversation_id)
        assistant_reply = generate_recipe_reply(history)
    except Exception as exc:
        return _error(f"Failed to continue chat: {exc}", 502)

    add_message(conversation_id, "assistant", assistant_reply)

    return jsonify(
        {
            "conversation_id": conversation_id,
            "assistant_message": assistant_reply,
        }
    )
