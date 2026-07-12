import pytest
import asyncio
from tools.word_counter import run as wc_run
from tools.json_minifier import run as json_run

@pytest.mark.asyncio
async def test_word_counter():
    events = []
    async for event in wc_run({"text": "hello world test"}):
        events.append(event)
        
    assert len(events) >= 6
    assert any("Words: 3" in e.get("message", "") for e in events if e.get("type") == "found")
    assert any("Characters: 16" in e.get("message", "") for e in events if e.get("type") == "found")
    assert events[-1]["type"] == "success"

@pytest.mark.asyncio
async def test_word_counter_empty():
    events = []
    async for event in wc_run({}):
        events.append(event)
    assert events[0]["type"] == "error"
    assert "required" in events[0]["message"]

@pytest.mark.asyncio
async def test_json_minifier_format():
    events = []
    async for event in json_run({"raw_json": '{"a": 1, "b": 2}', "action": "format"}):
        events.append(event)
        
    assert any(e.get("type") == "found" and '"a": 1' in e.get("message", "") for e in events)
    assert events[-1]["type"] == "success"

@pytest.mark.asyncio
async def test_json_minifier_minify():
    events = []
    async for event in json_run({"raw_json": '{"a": 1, "b": 2}', "action": "minify"}):
        events.append(event)
        
    assert any(e.get("type") == "found" and '{"a":1,"b":2}' in e.get("message", "") for e in events)
    assert events[-1]["type"] == "success"

@pytest.mark.asyncio
async def test_json_minifier_invalid():
    events = []
    async for event in json_run({"raw_json": '{a: 1}', "action": "minify"}):
        events.append(event)
        
    assert events[-1]["type"] == "error"
    assert "Invalid JSON" in events[-1]["message"]

