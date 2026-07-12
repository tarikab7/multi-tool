import asyncio
from main import run_tool_task

class MockQueue:
    def __init__(self):
        self.items = []
    async def put(self, item):
        self.items.append(item)

async def test_run_tool_task():
    queue = MockQueue()
    import main
    main.active_tasks["test_task"] = {"queue": queue, "status": "running"}

    class MockEvent:
        def __init__(self, t):
            self.type = t
        def to_dict(self):
            return {"type": self.type}

    async def mock_tool_func(params):
        yield {"type": "log", "message": "raw dict"}
        yield MockEvent("success")

    await run_tool_task("test_task", mock_tool_func, {})
    for item in queue.items:
        print(item)

asyncio.run(test_run_tool_task())
