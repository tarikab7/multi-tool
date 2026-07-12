import pytest
import asyncio
from tools import word_counter, json_minifier

@pytest.mark.asyncio
async def test_word_counter_success():
    params = {"text": "Hello world!\nThis is a test."}
    events = []
    async for event in word_counter.run(params):
        events.append(event)
    
    # We expect log, multiple found, and success
    assert any(e["type"] == "log" and "Tokenizing" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Characters: 28" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Words: 6" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Lines: 2" in e["message"] for e in events)
    assert any(e["type"] == "success" and "Counting finished" in e["message"] for e in events)

@pytest.mark.asyncio
async def test_word_counter_empty():
    params = {"text": "   "}
    events = []
    async for event in word_counter.run(params):
        events.append(event)
    
    assert len(events) == 1
    assert events[0]["type"] == "error"
    assert "Input text is required" in events[0]["message"]

@pytest.mark.asyncio
async def test_json_minifier_format():
    params = {
        "raw_json": '{"hello": "world", "nested": {"key": 1}}',
        "action": "format"
    }
    events = []
    async for event in json_minifier.run(params):
        events.append(event)

    assert any(e["type"] == "log" and "formatting" in e["message"] for e in events)
    
    found_event = next(e for e in events if e["type"] == "found")
    assert '    "hello": "world"' in found_event["message"]

    success_event = next(e for e in events if e["type"] == "success")
    assert "JSON parsed successfully" in success_event["message"]

@pytest.mark.asyncio
async def test_json_minifier_minify():
    params = {
        "raw_json": '{\n  "hello": "world",\n  "nested": {\n    "key": 1\n  }\n}',
        "action": "minify"
    }
    events = []
    async for event in json_minifier.run(params):
        events.append(event)

    assert any(e["type"] == "log" and "minifyting" in e["message"] for e in events)
    
    found_event = next(e for e in events if e["type"] == "found")
    assert found_event["message"] == '{"hello":"world","nested":{"key":1}}'

    success_event = next(e for e in events if e["type"] == "success")
    assert "JSON parsed successfully" in success_event["message"]

@pytest.mark.asyncio
async def test_json_minifier_invalid():
    params = {
        "raw_json": '{"hello": "world"', # missing closing brace
        "action": "format"
    }
    events = []
    async for event in json_minifier.run(params):
        events.append(event)
        
    error_event = next(e for e in events if e["type"] == "error")
    assert "Invalid JSON syntax" in error_event["message"]

@pytest.mark.asyncio
async def test_json_minifier_empty():
    params = {
        "raw_json": '  ',
        "action": "format"
    }
    events = []
    async for event in json_minifier.run(params):
        events.append(event)
        
    assert len(events) == 1
    assert events[0]["type"] == "error"
    assert "JSON input string is required" in events[0]["message"]
