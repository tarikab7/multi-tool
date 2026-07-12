class ToolEvent:
    """Standardized event class for tool outputs."""
    def __init__(self, type: str, **kwargs):
        self.type = type
        self.data = kwargs

    def to_dict(self):
        """Converts the event to a raw dictionary."""
        d = {"type": self.type}
        d.update(self.data)
        return d

def yield_log(msg: str) -> ToolEvent:
    """Yields a log message event."""
    return ToolEvent(type="log", message=msg)

def yield_progress(percent: float) -> ToolEvent:
    """Yields a progress event."""
    return ToolEvent(type="progress", percent=percent)

def yield_success(msg: str, data: dict = None) -> ToolEvent:
    """Yields a success event, optionally with extra data."""
    kwargs = {"message": msg}
    if data:
        kwargs.update(data)
    return ToolEvent(type="success", **kwargs)

def yield_error(msg: str) -> ToolEvent:
    """Yields an error event."""
    return ToolEvent(type="error", message=msg)
