import requests

DEFAULT_URL = 'http://127.0.0.1:11434'


class OllamaError(Exception):
    """Base exception for Ollama client errors."""
    pass


class ModelNotFound(OllamaError):
    """Raised when the requested model is not installed."""
    pass


class OllamaUnavailable(OllamaError):
    """Raised when Ollama is not reachable (e.g., connection refused)."""
    pass


class OllamaTimeout(OllamaError):
    """Raised when the request to Ollama times out."""
    pass


class OllamaClient:
    def __init__(self, base_url=DEFAULT_URL, timeout=120, session=None):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = session or requests.Session()

    def list_models(self):
        try:
            r = self.session.get(f'{self.base_url}/api/tags', timeout=self.timeout)
            r.raise_for_status()
            return sorted(m['name'] for m in r.json().get('models', []))
        except requests.Timeout as e:
            raise OllamaTimeout(f"Ollama request timed out after {self.timeout} seconds") from e
        except requests.ConnectionError as e:
            raise OllamaUnavailable(f"Cannot connect to Ollama at {self.base_url}") from e

    def chat_json(self, model, system, user, schema=None):
        messages = [
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': user}
        ]
        body = {
            'model': model,
            'messages': messages,
            'stream': False,
            'think': False,
            'format': schema or 'json',
            'options': {'temperature': 0, 'num_ctx': 8192},
            'truncate': False
        }
        url = f'{self.base_url}/api/chat'
        try:
            r = self.session.post(url, json=body, timeout=self.timeout)
        except requests.Timeout as e:
            raise OllamaTimeout(f'No answer after {self.timeout} seconds. Try a longer timeout or a smaller model.') from e
        except requests.ConnectionError as e:
            raise OllamaUnavailable(f'Ollama is not running at {self.base_url}') from e

        if not model:
            raise ModelNotFound('No model is installed. Run: ollama pull gemma4:e4b')

        if r.status_code == 404:
            raise ModelNotFound(f'Model {model} is not installed. Run: ollama pull {model}')

        if r.status_code == 400 and 'context' in r.text.lower():
            raise OllamaError('This part of the meeting is too long for the model. Use a shorter transcript.')

        r.raise_for_status()
        return r.json()['message']['content']
