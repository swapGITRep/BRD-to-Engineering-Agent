"""
skills/gemini_chat.py
─────────────────────────────────────────────────────────────────────────────
ChatOpenAI for Gemini's OpenAI-compatible endpoint. Gemini 3 attaches a
"thought signature" to each tool call (`extra_content`) and rejects the next
turn with HTTP 400 unless it is sent back. ChatOpenAI drops that field.
─────────────────────────────────────────────────────────────────────────────
"""
from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI

_KEY = "gemini_extra_content"  # AIMessage.additional_kwargs: {tool_call_id: extra_content}


class GeminiChatOpenAI(ChatOpenAI):

    def _create_chat_result(self, response: Any, generation_info: Any = None):
        result = super()._create_chat_result(response, generation_info)
        data = response if isinstance(response, dict) else response.model_dump()
        for choice, generation in zip(data.get("choices") or [], result.generations):
            extras = {
                call["id"]: call["extra_content"]
                for call in (choice.get("message") or {}).get("tool_calls") or []
                if call.get("extra_content")
            }
            if extras:
                generation.message.additional_kwargs[_KEY] = extras
        return result

    def _get_request_payload(self, input_: Any, *, stop: Any = None, **kwargs: Any) -> dict:
        payload = super()._get_request_payload(input_, stop=stop, **kwargs)
        extras: dict = {}
        for message in self._convert_input(input_).to_messages():
            if isinstance(message, AIMessage):
                extras.update(message.additional_kwargs.get(_KEY, {}))
        for message in payload.get("messages", []):
            for call in message.get("tool_calls") or []:
                if call.get("id") in extras:
                    call["extra_content"] = extras[call["id"]]
        return payload
