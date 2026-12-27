import os
import ipaddress
import urllib.parse
import requests
import time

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


def is_local_url(url: str) -> bool:
    """Check if a URL points to a local host.

    Returns True for http(s) URLs whose host is localhost, 127.x.x.x or ::1.
    Returns False otherwise (including non-http schemes, missing hosts, or
    hostnames that look like addresses but aren't valid loopback IPs).
    """
    if not url:
        return False

    parts = urllib.parse.urlsplit(url)
    
    # Scheme must be http or https
    if parts.scheme not in ('http', 'https'):
        return False
    
    host = parts.hostname
    if not host:
        return False
    
    # Exact match for 'localhost'
    if host == 'localhost':
        return True
    
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_loopback
    except ValueError:
        # Hostname is not a valid IP address and not 'localhost'
        return False


class OllamaClient:
    def __init__(self, base_url=DEFAULT_URL, timeout=120, session=None, retries=1, sleep=time.sleep):
        self.base_url = base_url.rstrip('/')
        
        # Check if the URL is local; if not, require opt-in via environment variable
        if not is_local_url(self.base_url):
            allow_remote = os.environ.get('MEETING_NOTES_ALLOW_REMOTE', '').strip()
            if allow_remote != '1':
                raise ValueError(
                    f"Non-local Ollama address detected: {self.base_url}. "
                    "To allow remote addresses, set environment variable MEETING_NOTES_ALLOW_REMOTE=1. "
                    "This protects your privacy by keeping transcripts on this machine."
                )
        
        self.timeout = timeout
        self.session = session or requests.Session()
        self.retries = retries
        self.sleep = sleep

    def _send(self, call):
        for attempt in range(self.retries + 1):
            try:
                return call()
            except requests.ConnectionError as e:
                if isinstance(e, requests.Timeout) or attempt == self.retries:
                    raise
                self.sleep(1)

    def list_models(self):
        try:
            r = self._send(lambda: self.session.get(f'{self.base_url}/api/tags', timeout=self.timeout))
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
            r = self._send(lambda: self.session.post(url, json=body, timeout=self.timeout))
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
