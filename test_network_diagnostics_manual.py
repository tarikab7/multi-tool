import asyncio
from tools.network_diagnostics import run

async def test_run():
    events = []
    async for e in run({"host": "8.8.8.8", "op_type": "dns"}):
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
