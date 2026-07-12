import asyncio
from tools.gif_tool import run

async def test_run():
    events = []
    async for e in run({"mode": "create", "input_path": "/app/dummy.mp4", "output_path": "/tmp/dummy.gif"}):
        if hasattr(e, "to_dict"):
            e = e.to_dict()
        events.append(e)
        if e.get("type") in ("success", "error"):
            break
    for e in events:
        print(e)
    if any(e.get("type") == "error" for e in events):
        print("ERROR found")
    else:
        print("SUCCESS")

if __name__ == "__main__":
    asyncio.run(test_run())
