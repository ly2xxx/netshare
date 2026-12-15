"""Security tests for the NetShare Flask app (netshare/app.py)."""
import io
import logging
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from netshare import app as netshare_app


@pytest.fixture
def netshare_env(monkeypatch, tmp_path):
    share = tmp_path / "share"
    share2 = tmp_path / "share2"
    share.mkdir()
    share2.mkdir()
    (share / "ok.txt").write_text("ok.txt contents")
    (share2 / "secret.txt").write_text("secret contents")

    monkeypatch.setattr(netshare_app.config, "shared_folders", [str(share)])
    monkeypatch.setattr(netshare_app, "save_folders_to_file", lambda: True)
    monkeypatch.setattr(netshare_app, "get_local_ip", lambda: "192.168.1.10")
    monkeypatch.setitem(netshare_app.app.config, "TESTING", True)
    netshare_app.rate_limit_storage.clear()

    with netshare_app.app.test_client() as client:
        yield client, share, share2, tmp_path

    netshare_app.rate_limit_storage.clear()


def test_is_safe_path_allows_base_and_child(netshare_env):
    _, share, _, _ = netshare_env
    assert netshare_app.is_safe_path(str(share), str(share)) is True
    assert netshare_app.is_safe_path(str(share), str(share / "ok.txt")) is True


def test_is_safe_path_rejects_outside_and_traversal(netshare_env):
    _, share, share2, _ = netshare_env
    assert netshare_app.is_safe_path(str(share), str(share2 / "secret.txt")) is False
    assert netshare_app.is_safe_path(str(share), str(share / ".." / "share2" / "secret.txt")) is False


def test_is_safe_path_returns_false_on_commonpath_value_error(netshare_env, monkeypatch):
    _, share, _, _ = netshare_env

    def raiser(paths):
        raise ValueError("different drives")

    monkeypatch.setattr(netshare_app.os.path, "commonpath", raiser)
    assert netshare_app.is_safe_path(str(share), str(share / "ok.txt")) is False


def test_is_safe_path_rejects_path_deeper_than_max_depth(netshare_env):
    _, share, _, _ = netshare_env
    parts = ["d"] * (netshare_app.SecurityConfig.MAX_PATH_DEPTH + 2)
    target = os.path.join(str(share), *parts)
    assert netshare_app.is_safe_path(str(share), target) is False


def test_browse_inside_shared_folder_returns_file(netshare_env):
    client, _, _, _ = netshare_env
    response = client.get("/browse/0/ok.txt", environ_base={"REMOTE_ADDR": "192.168.1.50"})
    assert response.status_code == 200
    assert b"ok.txt contents" in response.data


def test_browse_traversal_returns_403(netshare_env):
    client, _, _, _ = netshare_env
    for url in ("/browse/0/..%2fshare2/secret.txt", "/browse/0/../share2/secret.txt"):
        response = client.get(url, environ_base={"REMOTE_ADDR": "192.168.1.50"})
        assert response.status_code == 403, url


def test_browse_symlink_escape_returns_403(netshare_env):
    client, share, share2, _ = netshare_env
    try:
        os.symlink(str(share2), str(share / "out"), target_is_directory=True)
    except OSError:
        pytest.skip("symlink not supported")
    response = client.get("/browse/0/out/secret.txt", environ_base={"REMOTE_ADDR": "192.168.1.50"})
    assert response.status_code == 403


DENIED = {"success": False, "message": "Folder management is only allowed from the host computer"}


@pytest.mark.parametrize("remote_addr", ["127.0.0.1", "::1", "::ffff:127.0.0.1", "192.168.1.10"])
def test_is_host_request_true_for_loopback_and_local_ip(netshare_env, remote_addr):
    with netshare_app.app.test_request_context(environ_base={"REMOTE_ADDR": remote_addr}):
        assert netshare_app.is_host_request() is True


@pytest.mark.parametrize("remote_addr", ["192.168.1.50", "", None])
def test_is_host_request_false_for_other_missing_empty(netshare_env, monkeypatch, remote_addr):
    monkeypatch.setattr(netshare_app, "request", SimpleNamespace(remote_addr=remote_addr))
    assert netshare_app.is_host_request() is False


def test_host_only_decorator_allows_host_and_denies_non_host(netshare_env, caplog):
    def view():
        return "normal"

    wrapped = netshare_app.host_only(view)
    with netshare_app.app.test_request_context(environ_base={"REMOTE_ADDR": "127.0.0.1"}):
        assert wrapped() == "normal"
    with caplog.at_level(logging.WARNING, logger=netshare_app.app.logger.name):
        with netshare_app.app.test_request_context(environ_base={"REMOTE_ADDR": "192.168.1.50"}):
            response, status = wrapped()
            assert status == 403
            assert response.get_json() == DENIED
    assert "192.168.1.50" in caplog.text


def test_non_host_management_routes_return_403_and_leave_folders(netshare_env, caplog):
    client, share, _, tmp_path = netshare_env
    (tmp_path / "new").mkdir()
    lan = {"REMOTE_ADDR": "192.168.1.50"}
    requests = [
        lambda: client.get("/api/browse-filesystem", query_string={"path": str(tmp_path)}, environ_base=lan),
        lambda: client.post("/api/folders", json={"path": str(tmp_path / "new")}, environ_base=lan),
        lambda: client.delete("/api/folders/0", environ_base=lan),
    ]
    for send in requests:
        caplog.clear()
        with caplog.at_level(logging.WARNING, logger=netshare_app.app.logger.name):
            response = send()
        assert response.status_code == 403
        assert response.get_json() == DENIED
        assert "192.168.1.50" in caplog.text
        assert netshare_app.config.shared_folders == [str(share)]


def test_non_host_index_hides_management_and_full_paths(netshare_env):
    client, share, _, tmp_path = netshare_env
    response = client.get("/", environ_base={"REMOTE_ADDR": "192.168.1.50"})
    assert response.status_code == 200
    assert share.name.encode() in response.data
    assert b"folder-management" not in response.data
    assert str(tmp_path).encode() not in response.data


@pytest.mark.parametrize("remote_addr", ["127.0.0.1", "192.168.1.10"])
def test_host_can_browse_and_add_folder(netshare_env, remote_addr):
    client, _, _, tmp_path = netshare_env
    (tmp_path / "new").mkdir()
    host = {"REMOTE_ADDR": remote_addr}
    response = client.get("/api/browse-filesystem", query_string={"path": str(tmp_path)}, environ_base=host)
    assert response.status_code == 200
    response = client.post("/api/folders", json={"path": str(tmp_path / "new")}, environ_base=host)
    assert response.status_code == 200


@pytest.mark.parametrize("remote_addr", ["127.0.0.1", "192.168.1.10"])
def test_host_index_contains_management_controls(netshare_env, remote_addr):
    client, _, _, _ = netshare_env
    response = client.get("/", environ_base={"REMOTE_ADDR": remote_addr})
    assert response.status_code == 200
    assert b"folder-management" in response.data


def test_pytest_ini_testpaths_include_streamlit_and_root_tests():
    root = Path(__file__).resolve().parents[1]
    text = (root / "pytest.ini").read_text(encoding="utf-8")
    assert "testpaths = streamlit/tests tests" in text


@pytest.mark.parametrize("filename", ["evil.exe", "run.BAT"])
def test_upload_refuses_blocked_file_type(netshare_env, caplog, filename):
    client, share, _, _ = netshare_env
    caplog.clear()
    with caplog.at_level(logging.WARNING, logger=netshare_app.app.logger.name):
        response = client.post(
            "/upload/0",
            data={"file": (io.BytesIO(b"blocked contents"), filename)},
            content_type="multipart/form-data",
        )
    assert response.status_code == 403
    assert response.get_json() == {"success": False, "message": "File type not allowed"}
    assert filename in caplog.text
    assert not (share / filename).exists()


def test_upload_accepts_allowed_text_file(netshare_env):
    client, share, _, _ = netshare_env
    response = client.post(
        "/upload/0",
        data={"file": (io.BytesIO(b"notes contents"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    assert (share / "notes.txt").read_bytes() == b"notes contents"
