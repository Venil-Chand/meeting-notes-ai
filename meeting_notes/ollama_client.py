import os
import requests

DEFAULT_URL = "http://127.0.0.1:11434"


def base_url_from_env() -> str:
    """Read the Ollama address from the environment in one place."""
    return os.environ.get('MEETING_NOTES_OLLAMA_URL', DEFAULT_URL).rstrip('/')


class OllamaError(Exception):
    """Base exception for Ollama-related errors."""
    pass


class OllamaUnavailable(OllamaError):
    """Raised when Ollama is not running or unreachable."""
    pass


class OllamaTimeout(OllamaError):
    """Raised when the request to Ollama times out."""
    pass


class ModelNotFound(OllamaError):
    """Raised when a model is not installed on the Ollama server."""
    pass


class OllamaClient:
    def __init__(self, base_url: str = DEFAULT_URL, timeout: int = 120, session=None):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = session or requests.Session()

    def list_models(self) -> list[str]:
        try:
            r = self.session.get(f'{self.base_url}/api/tags', timeout=self.timeout)
            r.raise_for_status()
            return sorted(m['name'] for m in r.json().get('models', []))
        except requests.Timeout as e:
            raise OllamaTimeout(f"Request to Ollama timed out after {self.timeout} seconds") from e
        except requests.ConnectionError as e:
            raise OllamaUnavailable(f"Cannot connect to Ollama at {self.base_url}") from e

    def chat_json(self, model: str, system: str, user: str, schema=None) -> str:
        url = f'{self.base_url}/api/chat'
        messages = [
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': user}
        ]
        format_value = schema if schema is not None else 'json'
        body = {
            'model': model,
            'messages': messages,
            'stream': False,
            'format': format_value,
            'options': {'temperature': 0}
        }
        try:
            r = self.session.post(url, json=body, timeout=self.timeout)
        except requests.ConnectionError as e:
            raise OllamaUnavailable(f'Ollama is not running at {self.base_url}') from e

        if r.status_code == 404:
            raise ModelNotFound(f'Model {model} is not installed. Run: ollama pull {model}')

        r.raise_for_status()
        return r.json()['message']['content']

    def version(self) -> str:
        r = self.session.get(f'{self.base_url}/api/version', timeout=self.timeout)
        r.raise_for_status()
        return r.json()['version']
