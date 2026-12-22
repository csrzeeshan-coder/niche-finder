"""Small Gemini client: JSON answers, free-tier pacing, fallback models."""
import json, os, time
import requests

BASE = os.environ.get("GEMINI_BASE", "https://generativelanguage.googleapis.com/v1beta")
MODELS = [m.strip() for m in (os.environ.get("GEMINI_MODELS")
          or "gemini-flash-latest,gemini-3.6-flash,gemini-flash-lite-latest").split(",") if m.strip()]
PAUSE = float(os.environ.get("GEMINI_PAUSE", "13"))   # free tier can be as low as 5 requests/minute
_last = [0.0]


class LLMError(Exception):
    pass


def ask_json(prompt, check, media=(), tries=4):
    """Ask for JSON. `check(data)` must raise or return the cleaned data. Raises LLMError."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY secret nahi mila. README dekhein.")
    errors = []
    for model in MODELS:
        for attempt in range(tries):
            time.sleep(max(0, PAUSE - (time.time() - _last[0])))
            _last[0] = time.time()
            try:
                r = requests.post(
                    f"{BASE}/models/{model}:generateContent",
                    headers={"x-goog-api-key": key},
                    json={"contents": [{"role": "user", "parts": [*media, {"text": prompt}]}],
                          "generationConfig": {"responseMimeType": "application/json",
                                               "maxOutputTokens": 32000}},
                    timeout=300)
            except requests.RequestException as e:
                errors.append(f"{model}: network error {type(e).__name__}")
                continue
            if r.status_code != 200:
                errors.append(f"{model}: HTTP {r.status_code} {r.text[:200]}")
                print(errors[-1], flush=True)
                if r.status_code in (429, 500, 502, 503, 504):
                    if attempt < tries - 1:
                        time.sleep(PAUSE * 2 * (attempt + 1))
                    continue
                break                     # wrong key or unknown model: try the next model
            try:
                parts = r.json()["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                return check(json.loads(text))
            except (KeyError, IndexError, TypeError, ValueError, AttributeError) as e:
                errors.append(f"{model}: unusable answer ({e})")
                print(errors[-1], flush=True)
    raise LLMError("Gemini did not give a usable answer:\n" + "\n".join(errors[-6:]))
