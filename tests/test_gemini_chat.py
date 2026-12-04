"""Gemini's thought signature must survive a tool-call round trip (no network)."""
from __future__ import annotations

from langchain_core.messages import HumanMessage, ToolMessage

from skills.gemini_chat import GeminiChatOpenAI

SIGNATURE = {"google": {"thought_signature": "abc123"}}


def test_tool_call_extra_content_is_sent_back():
    llm = GeminiChatOpenAI(model="gemini-test", api_key="test-key")
    response = {
        "model": "gemini-test",
        "choices": [{"finish_reason": "tool_calls", "message": {
            "role": "assistant", "content": None,
            "tool_calls": [{"id": "call_1", "type": "function", "extra_content": SIGNATURE,
                            "function": {"name": "lookup", "arguments": "{}"}}],
        }}],
    }
    reply = llm._create_chat_result(response).generations[0].message
    payload = llm._get_request_payload(
        [HumanMessage("hi"), reply, ToolMessage("done", tool_call_id="call_1")]
    )
    assert payload["messages"][1]["tool_calls"][0]["extra_content"] == SIGNATURE
