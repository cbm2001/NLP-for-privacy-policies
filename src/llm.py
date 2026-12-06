"""Local Ollama client for the Q1 synthetic-edit notebook."""

import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener


class OllamaServerError(RuntimeError):
    """The local model failed to process a request after retries."""


def call_llm(prompt, model=None):
    """Return a single JSON-formatted edit from a locally installed model."""
    model = model or os.getenv("OLLAMA_MODEL") or "llama3.2:latest"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0, "num_predict": 1024},
    }
    request = Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    opener = build_opener(ProxyHandler({}))
    for attempt in range(3):
        try:
            with opener.open(request, timeout=300) as response:
                reply = json.load(response)
            break
        except HTTPError as error:
            if error.code == 404:
                raise RuntimeError(f"Check that Ollama has model {model} using 'ollama list'.") from None
            if not 500 <= error.code < 600:
                raise
            with error:
                detail = error.read(512).decode("utf-8", errors="replace")
            if attempt == 2:
                raise OllamaServerError(f"Ollama HTTP {error.code}: {detail}") from None
            print(f"Ollama HTTP {error.code}. Retrying ({attempt + 1}/2).", flush=True)
            time.sleep(2 ** (attempt + 1))
        except URLError as error:
            raise RuntimeError("Cannot reach local Ollama. Start the Ollama app and check 'ollama list'.") from error
    if reply.get("done_reason") == "length":
        return ""
    return reply["message"]["content"]
