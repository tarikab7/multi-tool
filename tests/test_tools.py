import pytest
from tools.word_counter import run as run_word_counter
from tools.json_minifier import run as run_json_minifier

@pytest.mark.asyncio
async def test_word_counter_empty():
    gen = run_word_counter({"text": ""})
    result = await anext(gen)
    assert result["type"] == "error"
    assert "required" in result["message"]

@pytest.mark.asyncio
async def test_word_counter_success():
    gen = run_word_counter({"text": "Hello world\nThis is a test"})
    results = [res async for res in gen]
    
    types = [r["type"] for r in results]
    assert "log" in types
    assert "found" in types
    assert "success" in types
    
    messages = [r["message"] for r in results]
    assert any("Characters: 26" in m for m in messages)
    assert any("Words: 6" in m for m in messages)
    assert any("Lines: 2" in m for m in messages)

@pytest.mark.asyncio
async def test_json_minifier_empty():
    gen = run_json_minifier({"raw_json": ""})
    result = await anext(gen)
    assert result["type"] == "error"
    assert "required" in result["message"]

@pytest.mark.asyncio
async def test_json_minifier_invalid():
    gen = run_json_minifier({"raw_json": "invalid json"})
    results = [res async for res in gen]
    
    types = [r["type"] for r in results]
    assert "log" in types
    assert "error" in types
    
    messages = [r["message"] for r in results]
    assert any("Invalid JSON syntax" in m for m in messages)

@pytest.mark.asyncio
async def test_json_minifier_format():
    gen = run_json_minifier({"raw_json": '{"a": 1, "b": 2}', "action": "format"})
    results = [res async for res in gen]
    
    types = [r["type"] for r in results]
    assert "found" in types
    assert "success" in types
    
    found_msg = next((r["message"] for r in results if r["type"] == "found"), None)
    assert found_msg is not None
    assert "{\n    \"a\": 1,\n    \"b\": 2\n}" in found_msg

@pytest.mark.asyncio
async def test_json_minifier_minify():
    gen = run_json_minifier({"raw_json": '{\n  "a": 1,\n  "b": 2\n}', "action": "minify"})
    results = [res async for res in gen]
    
    types = [r["type"] for r in results]
    assert "found" in types
    assert "success" in types
    
    found_msg = next((r["message"] for r in results if r["type"] == "found"), None)
    assert found_msg is not None
    assert '{"a":1,"b":2}' in found_msg
