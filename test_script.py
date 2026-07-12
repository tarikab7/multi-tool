import asyncio
from tools.utils import yield_log, yield_progress, yield_success, yield_error

def test():
    print(yield_log("test log").to_dict())
    print(yield_progress(50).to_dict())
    print(yield_success("success!").to_dict())
    print(yield_error("error!").to_dict())

test()
