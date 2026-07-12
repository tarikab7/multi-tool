import pytest
from tools import word_counter, json_minifier

@pytest.mark.asyncio
async def test_word_counter():
    events = []
    async for event in word_counter.run({"text": "Hello world"}):
        events.append(event)
    
    assert any(e.get("type") == "found" and "Characters: 11" in e.get("message", "") for e in events)
    assert any(e.get("type") == "found" and "Words: 2" in e.get("message", "") for e in events)
    assert any(e.get("type") == "found" and "Lines: 1" in e.get("message", "") for e in events)
    assert any(e.get("type") == "success" for e in events)

@pytest.mark.asyncio
async def test_json_minifier_minify():
    events = []
    async for event in json_minifier.run({"raw_json": '{"a": 1, "b": 2}', "action": "minify"}):
        events.append(event)
        
    found_event = next((e for e in events if e.get("type") == "found"), None)
    assert found_event is not None
    assert found_event["message"] == '{"a":1,"b":2}'
    assert any(e.get("type") == "success" for e in events)

@pytest.mark.asyncio
async def test_json_minifier_format():
    events = []
    async for event in json_minifier.run({"raw_json": '{"a":1,"b":2}', "action": "format"}):
        events.append(event)
        
    found_event = next((e for e in events if e.get("type") == "found"), None)
    assert found_event is not None
    assert "    \"a\": 1," in found_event["message"]
    assert any(e.get("type") == "success" for e in events)

@pytest.mark.asyncio
async def test_json_minifier_invalid():
    events = []
    async for event in json_minifier.run({"raw_json": '{"a": 1', "action": "minify"}):
        events.append(event)
        
    assert any(e.get("type") == "error" for e in events)
