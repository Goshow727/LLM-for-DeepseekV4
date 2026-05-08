import json
import pytest
from unittest.mock import MagicMock, patch
from client import chat


def _make_response(content, tool_calls=None):
    message = MagicMock()
    message.content = content
    message.tool_calls = tool_calls
    choice = MagicMock()
    choice.message = message
    response = MagicMock()
    response.choices = [choice]
    return response


def test_chat_returns_plain_text_response():
    response = _make_response("Hello there", tool_calls=None)
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = response

    with patch("client.OpenAI", return_value=mock_client):
        with patch.dict("os.environ", {"DEEPSEEK_API_KEY": "test-key"}):
            result = chat([{"role": "user", "content": "hello"}])

    assert result == "Hello there"


def test_chat_calls_api_with_tool_schemas():
    from tools import TOOL_SCHEMAS
    response = _make_response("Hi", tool_calls=None)
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = response

    with patch("client.OpenAI", return_value=mock_client):
        with patch.dict("os.environ", {"DEEPSEEK_API_KEY": "test-key"}):
            chat([{"role": "user", "content": "hi"}])

    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["tools"] == TOOL_SCHEMAS
    assert call_kwargs["tool_choice"] == "auto"


def test_chat_uses_default_model():
    response = _make_response("Hi", tool_calls=None)
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = response

    # Provide DEEPSEEK_API_KEY but omit DEEPSEEK_MODEL to test the default
    env = {"DEEPSEEK_API_KEY": "test-key"}
    with patch("client.OpenAI", return_value=mock_client):
        with patch.dict("os.environ", env, clear=True):
            chat([{"role": "user", "content": "hi"}])

    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == "deepseek-chat"


def test_chat_executes_tool_call_and_loops():
    tool_call = MagicMock()
    tool_call.id = "call_abc"
    tool_call.function.name = "list_directory"
    tool_call.function.arguments = json.dumps({"path": "."})

    first_response = _make_response(None, tool_calls=[tool_call])
    second_response = _make_response("You have 2 files.", tool_calls=None)

    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = [first_response, second_response]

    fake_handlers = {"list_directory": lambda args: "file1.txt\nfile2.txt"}

    with patch("client.OpenAI", return_value=mock_client):
        with patch("client.TOOL_HANDLERS", fake_handlers):
            with patch.dict("os.environ", {"DEEPSEEK_API_KEY": "test-key"}):
                result = chat([{"role": "user", "content": "list my files"}])

    assert result == "You have 2 files."
    assert mock_client.chat.completions.create.call_count == 2

    second_call_messages = mock_client.chat.completions.create.call_args_list[1].kwargs["messages"]
    tool_result_msg = second_call_messages[-1]
    assert tool_result_msg["role"] == "tool"
    assert tool_result_msg["tool_call_id"] == "call_abc"
    assert tool_result_msg["content"] == "file1.txt\nfile2.txt"


def test_chat_tool_execution_error_returned_as_string():
    tool_call = MagicMock()
    tool_call.id = "call_err"
    tool_call.function.name = "read_file"
    tool_call.function.arguments = json.dumps({"path": "/bad/path.txt"})

    first_response = _make_response(None, tool_calls=[tool_call])
    second_response = _make_response("I couldn't read that file.", tool_calls=None)

    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = [first_response, second_response]

    def failing_handler(args):
        raise FileNotFoundError("No such file")

    fake_handlers = {"read_file": failing_handler}

    with patch("client.OpenAI", return_value=mock_client):
        with patch("client.TOOL_HANDLERS", fake_handlers):
            with patch.dict("os.environ", {"DEEPSEEK_API_KEY": "test-key"}):
                result = chat([{"role": "user", "content": "read /bad/path.txt"}])

    assert result == "I couldn't read that file."
    second_messages = mock_client.chat.completions.create.call_args_list[1].kwargs["messages"]
    error_msg = second_messages[-1]
    assert "Error" in error_msg["content"]
