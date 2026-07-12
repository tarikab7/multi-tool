import asyncio
import os
from tools.broken_symlinks import run

async def test_run():
    # Setup dummy directory and symlink
    test_dir = "/tmp/test_symlinks"
    os.makedirs(test_dir, exist_ok=True)
    symlink_path = os.path.join(test_dir, "broken_link")
    if not os.path.exists(symlink_path):
        os.symlink("/nonexistent_path", symlink_path)
    
    events = []
    async for e in run({"dir_path": test_dir}):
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
        
    os.remove(symlink_path)
    os.rmdir(test_dir)

if __name__ == "__main__":
    asyncio.run(test_run())
