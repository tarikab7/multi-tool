def yield_log(msg: str) -> dict:
    return {"type": "log", "message": msg}

def yield_progress(percent: float) -> dict:
    return {"type": "progress", "percent": percent}

def yield_success(msg: str, data: dict = None) -> dict:
    d = {"type": "success", "message": msg}
    if data:
        d.update(data)
    return d

def yield_error(msg: str) -> dict:
    return {"type": "error", "message": msg}
