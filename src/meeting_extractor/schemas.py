"""Data models for extracted meeting actions."""
from pydantic import BaseModel

class ActionItem(BaseModel):
    owner: str | None = None
    task: str
    priority: str | None = None
    deadline: str | None = None


class MeetingActionItems(BaseModel):
    action_items: list[ActionItem]