import asyncio
from tools.folder_analyzer import run

async def test_run():
    events = []
    async for e in run({"directory": "/app"}):
        if hasattr(e, "to_dict"):
            e = e.to_dict()
        events.append(e)
        if e.get("type") in ("success", "error"):
            break
    print(f"Events collected: {len(events)}")
    for e in events:
        print(e)
    if any(e.get("type") == "error" for e in events):
        print("ERROR found")
    else:
        print("SUCCESS")

if __name__ == "__main__":
    asyncio.run(test_run())
