"""Start a llama.cpp model, ask it questions, stop it."""
import json
import os
import re
import signal
import subprocess
import time

import requests
from huggingface_hub import hf_hub_download

LLAMA = os.path.expanduser("~/.local/bin/llama")
PORT = 8090  # 8080 is already used on Colab
URL = f"http://127.0.0.1:{PORT}"
HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "models.json")) as f:
    MODELS = json.load(f)

_server = None  # the running server process

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "verdict": {"type": "string", "enum": ["Correct", "Incorrect"]},
        "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
    },
    "required": ["reason", "verdict", "confidence"],
}


def answer_schema(letters):
    return {
        "type": "object",
        "properties": {
            "explanation": {"type": "string"},
            "final_choice": {"type": "string", "enum": list(letters)},
        },
        "required": ["explanation", "final_choice"],
    }


def build_question(row):
    """Question, then the text if there is one, then the choices. Never the key."""
    parts = ["QUESTION: " + row["question"]]
    if row["text"]:
        parts.append("TEXT: " + row["text"])
    choices = json.loads(row["choices"])
    lines = [f"{letter}. {choice}" for letter, choice in choices.items()]
    parts.append("CHOICES:\n" + "\n".join(lines))
    return "\n\n".join(parts)


def stop_server():
    """Unload the model and free the GPU memory.

    'llama serve' only talks to a background service that holds the model,
    so we close our process and then stop the service.
    """
    global _server
    if _server is not None and _server.poll() is None:
        os.killpg(_server.pid, signal.SIGTERM)
        try:
            _server.wait(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(_server.pid, signal.SIGKILL)
            _server.wait()
    _server = None
    subprocess.run([LLAMA, "service", "stop"], capture_output=True)
    time.sleep(3)


def start_server(name, job):
    """name: a key of models.json. job: 'answer' or 'judge'."""
    global _server, URL
    stop_server()
    model = MODELS[name]
    path = hf_hub_download(model["repo"], model["file"])
    command = [LLAMA, "serve", "-m", path, "--alias", name,
               "--port", str(PORT), "-c", "16384", "-np", "4", "-ngl", "all",
               "--no-mmproj", "--seed", "42"] + model[job]
    with open("server.log", "w") as log:
        _server = subprocess.Popen(command, stdout=log, stderr=log,
                                   start_new_session=True)
    for _ in range(300):  # at most about 10 minutes
        time.sleep(2)
        with open("server.log", errors="replace") as log:
            # llama prints this line only when the model is loaded
            ready = re.search(r"is ready on (http\S+)", log.read())
        if ready:
            URL = ready.group(1).rstrip("/")
            return
        if _server.poll() is not None:
            raise RuntimeError("The server stopped. Read server.log")
    stop_server()
    raise RuntimeError("The model did not load. Read server.log")


def ask(name, system, user, schema, max_tokens):
    """Returns the schema fields plus 'seconds'. Fields are empty if it fails twice."""
    start = time.time()
    out = {field: "" for field in schema["properties"]}
    for limit in (max_tokens, 2 * max_tokens):  # one more try with more room
        body = {
            "model": name,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": 0,
            "seed": 42,
            "max_tokens": limit,
            "response_format": {"type": "json_schema",
                                "json_schema": {"name": "out", "schema": schema}},
        }
        r = requests.post(URL + "/v1/chat/completions", json=body, timeout=900)
        if not r.ok:
            raise RuntimeError(f"Server error {r.status_code}: {r.text[:500]}")
        choice = r.json()["choices"][0]
        if choice["finish_reason"] != "stop":
            continue  # the output was cut
        try:
            parsed = json.loads(choice["message"]["content"])
            out = {field: parsed[field] for field in schema["properties"]}
            break
        except (json.JSONDecodeError, KeyError, TypeError):
            continue
    out["seconds"] = round(time.time() - start, 1)
    return out
