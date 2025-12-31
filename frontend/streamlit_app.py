"""Streamlit chat UI for the AI Pharmacist assistant."""

from __future__ import annotations

import json
import os
import re
from typing import Any

import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/chat")

st.set_page_config(page_title="AI Pharmacist", page_icon="💊")
st.title("AI Pharmacist Assistant")
st.caption("Chat is stateless on the server; history is kept in your session only.")

LOADER_HTML = """
<div class="loader">
    <div class="dot"></div>
    <div class="dot"></div>
    <div class="dot"></div>
</div>
<style>
.loader {
    display: flex;
    gap: 8px;
    align-items: center;
    padding: 8px 0;
}
.loader .dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: linear-gradient(135deg, #00bcd4, #4caf50);
    animation: pulse 1s ease-in-out infinite;
}
.loader .dot:nth-child(2) { animation-delay: 0.15s; }
.loader .dot:nth-child(3) { animation-delay: 0.3s; }
@keyframes pulse {
    0%, 100% { transform: scale(0.7); opacity: 0.6; }
    50% { transform: scale(1.1); opacity: 1; }
}
</style>
"""


def init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "tool_events" not in st.session_state:
        st.session_state.tool_events = []


def is_rtl_text(text: str) -> bool:
    return bool(re.search(r"[\u0590-\u05FF]", text))


def render_bubble(role: str, content: str) -> None:
    avatar = "🧑" if role == "user" else "🤖"
    direction = "rtl" if is_rtl_text(content) else "ltr"
    align = "right" if direction == "rtl" else "left"
    html_content = content.replace("\n", "<br>")
    wrapped = f"<div style='text-align:{align}; direction:{direction};'>{html_content}</div>"
    with st.chat_message(role, avatar=avatar):
        st.markdown(wrapped, unsafe_allow_html=True)


def render_history() -> None:
    for msg in st.session_state.messages:
        render_bubble(msg["role"], msg["content"])


def stream_chat(prompt: str) -> None:
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Show the user's message immediately in the chat area.
    render_bubble("user", prompt)

    assistant_container = st.chat_message("assistant", avatar="🤖")
    loader_placeholder = assistant_container.empty()
    response_placeholder = assistant_container.empty()
    assistant_text = ""
    direction_assistant = "rtl" if is_rtl_text(prompt) else "ltr"
    align_assistant = "right" if direction_assistant == "rtl" else "left"

    try:
        with requests.post(
            BACKEND_URL,
            json={"messages": st.session_state.messages},
            stream=True,
            timeout=120,
        ) as resp:
            if resp.status_code != 200:
                st.error(f"Backend error: {resp.status_code} {resp.text}")
                return

            current_event = "message"
            with assistant_container:
                loader_placeholder.markdown(LOADER_HTML, unsafe_allow_html=True)
                for raw_line in resp.iter_lines(decode_unicode=True):
                    if raw_line is None:
                        continue
                    line = raw_line
                    if line == "":
                        current_event = "message"
                        continue
                    if line.startswith("event:"):
                        current_event = line.split(":", 1)[1].strip()
                        continue
                    if not line.startswith("data:"):
                        continue

                    # Preserve leading spaces in payload (avoid .strip()).
                    payload = line[len("data:") :]
                    if payload.startswith(":"):
                        payload = payload[1:]
                    if payload.startswith(" "):
                        payload = payload[1:]
                    if payload == "[DONE]":
                        break

                    if current_event == "tool":
                        try:
                            tool_event = json.loads(payload)
                            st.session_state.tool_events.append(tool_event)
                        except json.JSONDecodeError:
                            tool_event = {"raw": payload}
                        continue

                    if payload == "":
                        assistant_text += "\n"
                    else:
                        assistant_text += payload + "\n"
                    # Adjust direction if assistant text contains Hebrew.
                    if is_rtl_text(assistant_text):
                        direction_assistant = "rtl"
                        align_assistant = "right"
                    html_content = assistant_text.replace("\n", "<br>")
                    wrapped = (
                        f"<div style='text-align:{align_assistant}; direction:{direction_assistant};'>"
                        f"{html_content}</div>"
                    )
                    response_placeholder.markdown(wrapped, unsafe_allow_html=True)

    except requests.RequestException as err:  # network or timeout
        st.error(f"Request failed: {err}")
        return

    loader_placeholder.empty()
    st.session_state.messages.append({"role": "assistant", "content": assistant_text})


def render_tool_events() -> None:
    if not st.session_state.tool_events:
        return
    with st.expander("Tool calls"):
        icon_map = {
            "get_medication_details": "💊",
            "check_inventory": "📦",
            "get_user_prescriptions": "📄",
            "verify_drug_interaction": "⚠️",
        }
        for idx, event in enumerate(st.session_state.tool_events, start=1):
            name = event.get("name", "tool")
            icon = icon_map.get(name, "🛠️")
            st.markdown(f"**{icon} {idx}. {name}**")
            st.json(event)


init_state()
render_history()

if prompt := st.chat_input("Ask about a medication or stock..."):
    stream_chat(prompt)

render_tool_events()
