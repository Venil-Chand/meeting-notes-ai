"""Environment isolation: every test starts from the real environment plus what its own file sets on import, so
a test that switches to another fake model or Ollama address cannot affect the next one."""
import os

import pytest

_set_on_import = {}


def _restore(env):
    os.environ.clear()
    os.environ.update(env)


@pytest.hookimpl(wrapper=True)
def pytest_make_collect_report(collector):
    before = dict(os.environ)
    report = yield
    if isinstance(collector, pytest.Module):
        _set_on_import[collector.path] = {k: v for k, v in os.environ.items() if before.get(k) != v}
        _restore(before)
    return report


@pytest.fixture(autouse=True)
def isolated_environment(request):
    before = dict(os.environ)
    os.environ.update(_set_on_import.get(request.path, {}))
    yield
    _restore(before)
