import pytest
from tools.word_counter import run as run_word_counter
from tools.json_minifier import run as run_json_minifier

@pytest.mark.asyncio
async def test_word_counter_success():
    params = {"text": "Hello world\nThis is a test"}
    events = []
    async for event in run_word_counter(params):
        events.append(event)
    
    assert len(events) >= 5
    assert events[0] == {"type": "log", "message": "Tokenizing text inputs..."}
    assert any(e["type"] == "found" and "Characters: 26" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Words: 6" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Lines: 2" in e["message"] for e in events)
    assert events[-1] == {"type": "success", "message": "Counting finished."}

@pytest.mark.asyncio
async def test_word_counter_empty():
    params = {"text": "   "}
    events = []
    async for event in run_word_counter(params):
        events.append(event)
    
    assert len(events) == 1
    assert events[0] == {"type": "error", "message": "Input text is required."}

@pytest.mark.asyncio
async def test_json_minifier_format():
    params = {"raw_json": '{"a": 1, "b": 2}', "action": "format"}
    events = []
    async for event in run_json_minifier(params):
        events.append(event)
    
    assert len(events) == 3
    assert events[0]["type"] == "log"
    assert events[1]["type"] == "found"
    assert "{\n    \"a\": 1,\n    \"b\": 2\n}" in events[1]["message"]
    assert events[2] == {"type": "success", "message": "JSON parsed successfully."}

@pytest.mark.asyncio
async def test_json_minifier_minify():
    params = {"raw_json": '{\n  "a": 1,\n  "b": 2\n}', "action": "minify"}
    events = []
    async for event in run_json_minifier(params):
        events.append(event)
    
    assert len(events) == 3
    assert events[1]["type"] == "found"
    assert events[1]["message"] == '{"a":1,"b":2}'
    assert events[2] == {"type": "success", "message": "JSON parsed successfully."}

@pytest.mark.asyncio
async def test_json_minifier_invalid():
    params = {"raw_json": '{"a": 1, "b": }', "action": "minify"}
    events = []
    async for event in run_json_minifier(params):
        events.append(event)
    
    assert len(events) == 2
    assert events[0]["type"] == "log"
    assert events[1]["type"] == "error"
    assert "Invalid JSON syntax" in events[1]["message"]

@pytest.mark.asyncio
async def test_json_minifier_empty():
    params = {"raw_json": "   "}
    events = []
    async for event in run_json_minifier(params):
        events.append(event)
    
    assert len(events) == 1
    assert events[0] == {"type": "error", "message": "JSON input string is required."}
