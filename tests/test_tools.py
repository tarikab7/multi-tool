import pytest
from tools.word_counter import run as run_word_counter
from tools.json_minifier import run as run_json_minifier

@pytest.mark.asyncio
async def test_word_counter_success():
    params = {"text": "hello world\nthis is a test"}
    events = [event async for event in run_word_counter(params)]
    
    assert len(events) >= 5
    assert events[0]["type"] == "log"
    assert events[-1]["type"] == "success"
    
    found_events = [e for e in events if e.get("type") == "found"]
    messages = [e["message"] for e in found_events]
    
    assert any("Characters: 26" in m for m in messages)
    assert any("Words: 6" in m for m in messages)
    assert any("Lines: 2" in m for m in messages)

@pytest.mark.asyncio
async def test_word_counter_missing_text():
    params = {}
    events = [event async for event in run_word_counter(params)]
    
    assert len(events) == 1
    assert events[0]["type"] == "error"
    assert "Input text is required" in events[0]["message"]

@pytest.mark.asyncio
async def test_json_minifier_format_success():
    params = {
        "raw_json": "{\"a\": 1, \"b\": 2}",
        "action": "format"
    }
    events = [event async for event in run_json_minifier(params)]
    
    assert events[0]["type"] == "log"
    assert events[1]["type"] == "found"
    assert "{\n    \"a\": 1,\n    \"b\": 2\n}" in events[1]["message"]
    assert events[2]["type"] == "success"

@pytest.mark.asyncio
async def test_json_minifier_minify_success():
    params = {
        "raw_json": "{\n  \"a\": 1,\n  \"b\": 2\n}",
        "action": "minify"
    }
    events = [event async for event in run_json_minifier(params)]
    
    assert events[0]["type"] == "log"
    assert events[1]["type"] == "found"
    assert "{\"a\":1,\"b\":2}" in events[1]["message"]
    assert events[2]["type"] == "success"

@pytest.mark.asyncio
async def test_json_minifier_invalid_json():
    params = {
        "raw_json": "{invalid json}",
        "action": "minify"
    }
    events = [event async for event in run_json_minifier(params)]
    
    assert events[1]["type"] == "error"
    assert "Invalid JSON syntax" in events[1]["message"]

@pytest.mark.asyncio
async def test_json_minifier_missing_json():
    params = {}
    events = [event async for event in run_json_minifier(params)]
    
    assert len(events) == 1
    assert events[0]["type"] == "error"
    assert "JSON input string is required" in events[0]["message"]
