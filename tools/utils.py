from typing import Dict, Any, Optional

class ToolEvent:
    """Standardized event class for tool outputs."""
    def __init__(self, type: str, **kwargs):
        self.type = type
        self.data = kwargs

    def to_dict(self) -> Dict[str, Any]:
        """Convert the event to a raw dictionary."""
        d = {"type": self.type}
        d.update(self.data)
        return d

def yield_log(msg: str) -> ToolEvent:
    """Yield a log message event."""
    return ToolEvent(type="log", message=msg)

def yield_progress(percent: float) -> ToolEvent:
    """Yield a progress update event."""
    return ToolEvent(type="progress", percent=percent)

def yield_success(msg: str, data: Optional[Dict[str, Any]] = None) -> ToolEvent:
    """Yield a success event, optionally with additional data."""
    kwargs = {"message": msg}
    if data:
        kwargs.update(data)
    return ToolEvent(type="success", **kwargs)

def yield_error(msg: str) -> ToolEvent:
    """Yield an error event."""
    return ToolEvent(type="error", message=msg)
