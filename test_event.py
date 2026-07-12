from tools.utils import ToolEvent

e = ToolEvent("log", message="hello")
print(hasattr(e, "to_dict"))
print(e.to_dict())
