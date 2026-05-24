import json
from urllib.error import HTTPError, URLError
from urllib import request

from repopilot.config import get_deepseek_config


def call_deepseek(messages: list[dict], temperature: float = 0.2) -> str:
    config = get_deepseek_config()
    url = config["base_url"].rstrip("/") + "/chat/completions"

    payload = {
        "model": config["model"],
        "messages": messages,
        "temperature": temperature,
    }

    req = request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {config['api_key']}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"DeepSeek API request failed with HTTP {error.code}: {details}") from error
    except URLError as error:
        raise RuntimeError(f"DeepSeek API request failed: {error}") from error

    return body["choices"][0]["message"]["content"]
