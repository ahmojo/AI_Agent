from unittest.mock import MagicMock, patch

from google.genai import types

import main


def _text_response(text):
    response = MagicMock()
    response.candidates = [MagicMock(content=types.Content(role="model", parts=[types.Part(text=text)]))]
    response.function_calls = None
    response.text = text
    response.usage_metadata = None
    return response


def _function_call_response(name, args):
    function_call = types.FunctionCall(name=name, args=args)
    response = MagicMock()
    response.candidates = [
        MagicMock(
            content=types.Content(
                role="model",
                parts=[types.Part(function_call=function_call)],
            )
        )
    ]
    response.function_calls = [function_call]
    response.text = None
    response.usage_metadata = None
    return response


def test_main_prints_model_text_without_calling_gemini_api(monkeypatch, capsys):
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = _text_response("sandbox is ready")

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(main.sys, "argv", ["main.py", "inspect the calculator"])

    with (
        patch("main.load_dotenv"),
        patch("main.genai.Client", return_value=mock_client) as mock_client_cls,
    ):
        main.main()

    mock_client_cls.assert_called_once_with(api_key="test-key")
    mock_client.models.generate_content.assert_called_once()
    captured = capsys.readouterr()
    assert "sandbox is ready" in captured.out


def test_main_executes_mocked_function_call_then_returns_text(monkeypatch, capsys):
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        _function_call_response("get_files_info", {"directory": "."}),
        _text_response("listed the sandbox"),
    ]

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(main.sys, "argv", ["main.py", "list files"])

    with (
        patch("main.load_dotenv"),
        patch("main.genai.Client", return_value=mock_client),
        patch("main.call_function") as mock_call_function,
    ):
        mock_call_function.return_value = types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name="get_files_info",
                    response={"result": "listed"},
                )
            ],
        )
        main.main()

    assert mock_client.models.generate_content.call_count == 2
    mock_call_function.assert_called_once()
    captured = capsys.readouterr()
    assert "listed the sandbox" in captured.out
