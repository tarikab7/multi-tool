class ToolEvent:
    """Represents a standardized event yielded by a tool."""
    def __init__(self, type: str, **kwargs):
        self.type = type
        self.data = kwargs

    def to_dict(self):
        d = {"type": self.type}
        d.update(self.data)
        return d

def yield_log(msg: str) -> ToolEvent:
    """Helper to yield a log message."""
    return ToolEvent(type="log", message=msg)

def yield_progress(percent: float) -> ToolEvent:
    """Helper to yield progress percentage."""
    return ToolEvent(type="progress", percent=percent)

def yield_success(msg: str, data: dict = None) -> ToolEvent:
    """Helper to yield a success event."""
    kwargs = {"message": msg}
    if data:
        kwargs.update(data)
    return ToolEvent(type="success", **kwargs)

def yield_error(msg: str) -> ToolEvent:
    """Helper to yield an error event."""
    return ToolEvent(type="error", message=msg)
