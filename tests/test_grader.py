import ast
from copy import deepcopy
import json
from pathlib import Path
import re
import tempfile
import unittest

from tools.grade import ROOT, SAMPLES, check_samples, run_case, same_json
from tools.public_fixtures import FakeClock, ScriptedTransport


class GraderTests(unittest.TestCase):
    def test_public_case_index_and_links(self):
        samples = json.loads(SAMPLES.read_text(encoding="utf-8"))["cases"]
        check_samples(samples)
        questions = (ROOT / "EXERCISES.md").read_text(encoding="utf-8")
        ids = re.findall(r"^### (Q\d{2}) · ", questions, flags=re.M)
        self.assertEqual(ids, sorted(samples))
        for path in ROOT.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            self.assertEqual(len(re.findall(r"^```", text, flags=re.M)) % 2, 0, path.name)
            for link in re.findall(r"\[[^\]\n]+\]\(([^ )]+)\)", text):
                if link.startswith("https://"):
                    continue
                target, _, anchor = link.partition("#")
                expected = path.parent / (target or path.name)
                self.assertTrue(expected.is_file(), link)
                if anchor:
                    self.assertIn(f'<a name="{anchor}"></a>', expected.read_text(encoding="utf-8"))
        for snippet in re.findall(r"^```python\n(.*?)\n```$", questions, re.M | re.S):
            compile(snippet, "EXERCISES.md", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)

    def test_script_module_and_file_in_independent_work_dir(self):
        with tempfile.TemporaryDirectory() as folder:
            submission = Path(folder)
            (submission / "echo_case.py").write_text("print(input())\n", encoding="utf-8")
            case = {
                "steps": [
                    {"kind": "write", "path": "x.txt", "text": "索引\n"},
                    {"kind": "file", "path": "x.txt", "text": "索引\n"},
                    {"kind": "script", "target": "echo_case.py", "stdin": "输入\n", "stdout": "输入\n"},
                    {"kind": "module", "target": "echo_case", "stdin": "新的\n", "stdout": "新的\n"},
                ]
            }
            self.assertIsNone(run_case(case, submission, 5))
            self.assertFalse((submission / "x.txt").exists())
            case["steps"][2]["stdout"] = "wrong\n"
            self.assertIn("step 3: stdout", run_case(case, submission, 5))

    def test_probe_stays_offline(self):
        code = (
            "import socket\n"
            "try:\n"
            "    socket.socket().connect(('127.0.0.1', 11434))\n"
            "except ConnectionError as exc:\n"
            "    assert str(exc) == 'Network is disabled during public grading'\n"
            "else:\n"
            "    raise AssertionError('network enabled')\n"
            "print('true')"
        )
        case = {"steps": [{"kind": "probe", "target": code, "json": True}]}
        self.assertIsNone(run_case(case, ROOT, 5))
        self.assertFalse(same_json({"a": [True]}, {"a": [1]}))

    def test_provider_fixtures_cover_full_round_trip(self):
        data = json.loads((ROOT / "datasets" / "Q59_backends.json").read_text(encoding="utf-8"))
        self.assertEqual(set(data["backends"]), {"ollama", "deepseek", "qwen"})
        clock = FakeClock()
        for name, spec in data["backends"].items():
            with self.subTest(name=name):
                steps = [spec["ask"], *spec["agent_steps"]]
                if name == "qwen":
                    base_url = spec["env"]["DASHSCOPE_BASE_URL"]
                    self.assertRegex(
                        base_url,
                        r"^https://[a-z0-9-]+\.cn-beijing\.maas\.aliyuncs\.com/compatible-mode/v1$",
                    )
                    self.assertTrue(
                        all(step["request"]["url"] == base_url + "/chat/completions" for step in steps)
                    )
                transport = ScriptedTransport(steps)
                messages = steps[2]["request"]["body"]["messages"]
                self.assertEqual(messages[-2]["role"], "assistant")
                self.assertEqual(messages[-1]["role"], "tool")
                key = "tool_name" if name == "ollama" else "tool_call_id"
                self.assertIn(key, messages[-1])
                for step in steps:
                    response = transport.post(**step["request"], timeout=30 - clock.now())
                    self.assertEqual(response["status"], 200)
                    self.assertIsInstance(json.loads(response["body"]), dict)
                transport.assert_finished()

    def test_transport_checks_argument_wire_type(self):
        data = json.loads((ROOT / "datasets" / "Q59_backends.json").read_text(encoding="utf-8"))
        step = data["backends"]["deepseek"]["agent_steps"][1]
        broken = deepcopy(step["request"])
        call = broken["body"]["messages"][-2]["tool_calls"][0]["function"]
        call["arguments"] = json.loads(call["arguments"])
        with self.assertRaisesRegex(AssertionError, "unexpected request body"):
            ScriptedTransport([step]).post(**broken, timeout=30)


if __name__ == "__main__":
    unittest.main()
