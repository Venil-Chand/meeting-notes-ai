"""Environment isolation: every test starts from the real environment plus what its own file sets on import, so
a test that switches to another fake model, Ollama address or folder cannot affect the next one. Only tests marked
`ollama` can reach the real model server: any other test would be slow and give a different result each time."""
import os
import socket
import sys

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
    before, folder = dict(os.environ), os.getcwd()
    os.environ.update(_set_on_import.get(request.path, {}))
    yield
    os.chdir(folder)
    _restore(before)


@pytest.fixture(autouse=True)
def no_real_model(request, monkeypatch):
    if request.node.get_closest_marker("ollama"):
        return
    connect = socket.socket.connect

    def guarded(self, address):
        if isinstance(address, tuple) and address[1] == 11434:
            raise ConnectionRefusedError("tests may not call the real Ollama server: set MEETING_NOTES_FAKE_MODEL=1")
        return connect(self, address)

    monkeypatch.setattr(socket.socket, "connect", guarded)


@pytest.fixture(autouse=True)
def page_must_not_crash(monkeypatch):
    """A test may look at one widget while the rest of the page has crashed: any error on the page fails the test."""
    testing = sys.modules.get("streamlit.testing.v1")
    if testing is None:  # this test file does not open the app
        return
    run = testing.AppTest._run

    def checked(self, *args, **kwargs):
        page = run(self, *args, **kwargs)
        errors = [e.message for e in page.exception]
        assert not errors, f"the page shows an error: {errors}"
        return page

    monkeypatch.setattr(testing.AppTest, "_run", checked)


_endless = []


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """A page that reloads without end costs a minute in every test that opens it: two of them say enough."""
    report = yield
    if call.excinfo and "script run timed out" in str(call.excinfo.value):
        _endless.append(item.nodeid)
        if len(_endless) == 2:
            item.session.shouldfail = "two pages never finish"
    return report
