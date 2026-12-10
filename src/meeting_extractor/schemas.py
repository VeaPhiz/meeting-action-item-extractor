"""Data models for extracted meeting actions."""
class ActionItem(BaseModel):
    owner: str
    task: str
    priority: str | None = None
    deadline: str | None = None