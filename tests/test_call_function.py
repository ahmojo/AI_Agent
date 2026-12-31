from unittest.mock import patch

from google.genai import types

from functions.call_function import call_function


def test_call_function_dispatches_known_tool_and_injects_sandbox():
    function_call = types.FunctionCall(
        name="get_files_info",
        args={"directory": "."},
    )

    with patch(
        "functions.call_function.get_files_info",
        return_value="listed",
    ) as mocked_list:
        result = call_function(function_call)

    mocked_list.assert_called_once_with(directory=".", working_directory="./calculator")
    assert result.role == "tool"
    assert result.parts[0].function_response.name == "get_files_info"
    assert result.parts[0].function_response.response == {"result": "listed"}


def test_call_function_returns_error_for_unknown_tool():
    function_call = types.FunctionCall(name="delete_everything", args={})

    result = call_function(function_call)

    assert result.parts[0].function_response.response == {
        "error": "Unknown function: delete_everything"
    }
