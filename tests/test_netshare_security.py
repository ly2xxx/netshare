"""Security tests for the NetShare Flask app (netshare/app.py)."""
import logging
import os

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
