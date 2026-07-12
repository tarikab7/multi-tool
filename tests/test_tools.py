import pytest
import pytest_asyncio
import json
from tools import word_counter, json_minifier

@pytest.mark.asyncio
async def test_word_counter_empty():
    params = {"text": ""}
    events = []
    async for event in word_counter.run(params):
        events.append(event)
    
    assert len(events) == 1
    assert events[0]["type"] == "error"
    assert "required" in events[0]["message"]

@pytest.mark.asyncio
async def test_word_counter_success():
    params = {"text": "Hello world\nThis is a test"}
    events = []
    async for event in word_counter.run(params):
        events.append(event)
    
    assert any(e["type"] == "log" and "Tokenizing" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Characters: 26" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Words: 6" in e["message"] for e in events)
    assert any(e["type"] == "found" and "Lines: 2" in e["message"] for e in events)
    assert any(e["type"] == "success" and "Counting finished." in e["message"] for e in events)

@pytest.mark.asyncio
async def test_json_minifier_empty():
    params = {"raw_json": ""}
    events = []
    async for event in json_minifier.run(params):
        events.append(event)
        
    assert len(events) == 1
    assert events[0]["type"] == "error"
    assert "required" in events[0]["message"]

@pytest.mark.asyncio
async def test_json_minifier_format():
    input_json = '{"key":"value"}'
    params = {"raw_json": input_json, "action": "format"}
    events = []
    async for event in json_minifier.run(params):
        events.append(event)
        
    assert any(e["type"] == "found" for e in events)
    found_event = next(e for e in events if e["type"] == "found")
    assert "    \"key\": \"value\"" in found_event["message"]

@pytest.mark.asyncio
async def test_json_minifier_minify():
    input_json = '{\n    "key": "value"\n}'
    params = {"raw_json": input_json, "action": "minify"}
    events = []
    async for event in json_minifier.run(params):
        events.append(event)
        
    assert any(e["type"] == "found" for e in events)
    found_event = next(e for e in events if e["type"] == "found")
    assert found_event["message"] == '{"key":"value"}'

@pytest.mark.asyncio
async def test_json_minifier_invalid():
    input_json = '{key:"value"}'
    params = {"raw_json": input_json}
    events = []
    async for event in json_minifier.run(params):
        events.append(event)
        
    assert any(e["type"] == "error" and "Invalid JSON" in e["message"] for e in events)
