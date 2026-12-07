"""Pluggable LLM layer. Default: deterministic offline. Set LLM_BASE_URL (OpenAI-compatible, e.g. Spark vLLM) to enable."""
import os, json, urllib.request

def complete(prompt, fallback):
    base = os.environ.get("LLM_BASE_URL")
    if not base:
        return fallback
    body = json.dumps({"model": os.environ.get("LLM_MODEL", "default"),
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", body,
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("LLM_API_KEY", "none")})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["choices"][0]["message"]["content"]
    except Exception:
        return fallback
