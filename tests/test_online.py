import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from voice_caption import keys, online
from voice_caption.core import Settings
from voice_caption.pipeline import Translator

ANSWERS = {
    "claude": {"stop_reason": "end_turn", "content": [{"type": "thinking", "thinking": ""},
                                                      {"type": "text", "text": " 엄호해 줘 "}]},
    "openai": {"status": "completed", "output": [
        {"type": "reasoning", "summary": []},
        {"type": "message", "content": [{"type": "output_text", "text": " 엄호해 줘 "}]}]},
    "gemini": {"candidates": [{"finishReason": "STOP", "content": {"parts": [
        {"text": "생각", "thought": True}, {"text": " 엄호해 줘 "}]}}]},
}
CUT_OFF = {
    "claude": {"stop_reason": "refusal", "content": []},
    "openai": {"status": "incomplete", "output": []},
    "gemini": {"promptFeedback": {"blockReason": "SAFETY"}},
}


def reply(body):
    return io.BytesIO(json.dumps(body).encode())


def http_error(code, message):
    return HTTPError("https://example.test", code, "", {}, reply({"error": {"message": message}}))


class LocalModel:
    def translate(self, text):
        return "로컬 결과"


def translator(service="claude", local=True, **changes):
    """Skips loading Argos; everything else is the real class."""
    with patch.object(Translator, "_load_local", return_value=LocalModel() if local else None):
        model = online.SERVICES[service].models[0][0]
        return Translator(Settings(service=service, service_model=model, **changes))


class OnlineTests(unittest.TestCase):
    def setUp(self):
        stored = patch.object(keys, "load", return_value="secret-key")
        stored.start()
        self.addCleanup(stored.stop)

    def test_each_service_gets_its_own_request_and_answer_format(self):
        expected = {
            "claude": ("https://api.anthropic.com/v1/messages", "X-api-key", "secret-key"),
            "openai": ("https://api.openai.com/v1/responses", "Authorization", "Bearer secret-key"),
            "gemini": ("https://generativelanguage.googleapis.com/v1beta/models/gemini-4-carbon:generateContent",
                       "X-goog-api-key", "secret-key"),
        }
        self.assertEqual(set(expected), set(online.SERVICES))
        for service, (url, header, value) in expected.items():
            with self.subTest(service=service), patch.object(online, "urlopen") as urlopen:
                urlopen.return_value = reply(ANSWERS[service])
                text, backend = translator(service).translate("cover me")
                request = urlopen.call_args.args[0]
                self.assertEqual((text, backend), ("엄호해 줘", online.SERVICES[service].label))
                self.assertEqual((request.full_url, request.get_header(header)), (url, value))
                self.assertNotIn("secret-key", request.full_url)
                self.assertIn("cover me", request.data.decode())
                self.assertIn("Korean", request.data.decode())

    def test_recent_lines_are_sent_as_context_and_stay_bounded(self):
        with patch.object(online, "urlopen", side_effect=lambda *a, **k: reply(ANSWERS["claude"])) as urlopen:
            subject = translator()
            for index in range(9):
                subject.translate(f"line-{index}")
        body = urlopen.call_args.args[0].data.decode()
        self.assertNotIn("line-1 ", body)
        self.assertIn("line-2 ", body)
        self.assertIn("line-8", body)

    def test_unfinished_or_refused_answers_fall_back_to_local(self):
        for service, body in CUT_OFF.items():
            with self.subTest(service=service), patch.object(online, "urlopen", return_value=reply(body)):
                text, backend = translator(service).translate("hello")
                self.assertEqual(text, "로컬 결과")
                self.assertIn(online.SERVICES[service].label, backend)

    def test_connection_problems_fall_back_to_local(self):
        for failure in (URLError("offline"), TimeoutError(), ConnectionResetError(), http_error(529, "Overloaded")):
            with self.subTest(failure=failure), patch.object(online, "urlopen", side_effect=failure):
                text, backend = translator().translate("hello")
                self.assertEqual(text, "로컬 결과")
                self.assertTrue(backend.startswith("로컬"))

    def test_failure_without_local_model_is_reported_without_the_key(self):
        # OpenAI repeats the rejected key in its message.
        for service, code, message in (("openai", 401, "Incorrect API key provided: secret-key"),
                                       ("gemini", 400, "API key not valid.")):
            with self.subTest(service=service), \
                    patch.object(online, "urlopen", side_effect=http_error(code, message)), \
                    self.assertRaises(RuntimeError) as caught:
                translator(service, local=False).translate("hello")
            self.assertIn("API 키를 확인하세요", str(caught.exception))
            self.assertNotIn("secret-key", str(caught.exception))

    def test_local_mode_never_contacts_a_service(self):
        with patch.object(Translator, "_load_local", return_value=LocalModel()), \
                patch.object(online, "urlopen") as urlopen:
            self.assertEqual(Translator(Settings()).translate("hello"), ("로컬 결과", "로컬"))
        urlopen.assert_not_called()


class KeyTests(unittest.TestCase):
    def test_keys_are_trimmed_kept_per_service_and_removable(self):
        self.addCleanup(keys.save, "test-a", "")
        keys.save("test-a", "  abc-123\n")
        self.assertEqual(keys.load("test-a"), "abc-123")
        self.assertEqual(keys.load("test-b"), "")
        keys.save("test-a", "")
        self.assertEqual(keys.load("test-a"), "")
        keys.save("test-a", "")

    def test_keys_that_cannot_be_an_http_header_are_rejected_without_echo(self):
        for bad in ("한글키", "two words", "line\nbreak"):
            with self.subTest(bad=bad), self.assertRaises(ValueError) as caught:
                keys.save("test-a", bad)
            self.assertNotIn(bad, str(caught.exception))


if __name__ == "__main__":
    unittest.main()
