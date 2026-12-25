from uuid import uuid4

import streamlit as st
from pydantic import BaseModel, ValidationError

from schemas import ResearchBrief


class _SavedMission(BaseModel):
    id: str
    topic: str
    mode: str
    date: str
    time: str
    brief: ResearchBrief
    logs: list[dict[str, str]]


_browser_history = st.components.v2.component(
    "techbrief_mission_history",
    js="""
    const processed = new WeakMap();
    const storageKey = "techbrief-ai.mission-history.v1";

    export default function({data, parentElement, setStateValue}) {
        if (processed.get(parentElement) === data.id) return;
        processed.set(parentElement, data.id);

        try {
            if (data.action === "clear") localStorage.removeItem(storageKey);
            const raw = localStorage.getItem(storageKey);
            let parsed = [];
            try {
                if (raw) parsed = JSON.parse(raw);
            } catch (error) {
                if (!(error instanceof SyntaxError)) throw error;
            }
            let history = Array.isArray(parsed) ? parsed : [];

            if (data.action === "save") {
                history = [data.entry, ...history.filter(item => item?.id !== data.entry.id)]
                    .slice(0, 12);
                localStorage.setItem(storageKey, JSON.stringify(history));
            }
            setStateValue("response", {id: data.id, history: history.slice(0, 12)});
        } catch {
            setStateValue("response", {id: data.id, failed: true});
        }
    }
    """,
)


def sync_mission_history() -> None:
    """Restore or update the completed missions saved in this browser."""
    if "history_command" not in st.session_state:
        _queue_history_command("load")

    command = st.session_state.history_command
    result = _browser_history(
        key="browser_mission_history",
        data=command,
        on_response_change=lambda: None,
    )
    response = result.response
    if not response or response.get("id") != command["id"]:
        return
    if st.session_state.get("history_ack") == command["id"]:
        return

    st.session_state.history_ack = command["id"]
    st.session_state.history_storage_failed = response.get("failed", False)
    if st.session_state.history_storage_failed:
        return

    restored = []
    for entry in response.get("history", []):
        try:
            mission = _SavedMission.model_validate(entry)
        except ValidationError:
            continue
        restored.append({**mission.model_dump(), "brief": mission.brief})
    st.session_state.mission_history = restored


def save_mission(entry: dict) -> None:
    """Add a completed mission to the session and queue a browser write."""
    st.session_state.mission_history.insert(0, entry)
    st.session_state.mission_history = st.session_state.mission_history[:12]
    _queue_history_command("save", entry=_SavedMission.model_validate(entry).model_dump(mode="json"))


def clear_mission_history() -> None:
    """Clear the visible history and queue removal of its browser copy."""
    st.session_state.mission_history = []
    _queue_history_command("clear")


def _queue_history_command(action: str, **data) -> None:
    st.session_state.history_command = {"id": uuid4().hex, "action": action, **data}
