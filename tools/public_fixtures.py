"""Transport doubles for the public model-backend cases."""

from copy import deepcopy
import json


def wire_value(body):
    result = deepcopy(body)
    for message in result["messages"]:
        content = message.get("content")
        if isinstance(content, str) and content.lstrip().startswith("{"):
            message["content"] = ("json-encoded string", json.loads(content))
        for call in message.get("tool_calls", []):
            arguments = call["function"].get("arguments")
            if isinstance(arguments, str):
                call["function"]["arguments"] = ("json-encoded string", json.loads(arguments))
    return result


class ScriptedTransport:
    def __init__(self, steps):
        self.steps = iter(steps)
        self.timeouts = []

    def post(self, url, *, headers, body, timeout):
        expected_step = next(self.steps, None)
        assert expected_step is not None, "unexpected HTTP request"
        expected = expected_step["request"]
        assert url == expected["url"], (url, expected["url"])
        assert {k.lower(): v for k, v in headers.items()} == {
            k.lower(): v for k, v in expected["headers"].items()
        }, "unexpected headers"
        assert wire_value(body) == wire_value(expected["body"]), "unexpected request body"
        assert 0 < timeout <= 30, timeout
        self.timeouts.append(timeout)
        response = deepcopy(expected_step["response"])
        if not isinstance(response["body"], str):
            response["body"] = json.dumps(response["body"], ensure_ascii=False)
        return response

    def assert_finished(self):
        assert next(self.steps, None) is None, "not all expected requests were made"


class FakeClock:
    def __init__(self):
        self.elapsed = 0.0
        self.delays = []

    def now(self):
        return self.elapsed

    def wait(self, seconds):
        self.delays.append(seconds)
        self.elapsed += seconds
