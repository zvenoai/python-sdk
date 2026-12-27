"""Файлы и контейнеры: multipart-загрузка, скачивание, перенос результата в Files API."""

from __future__ import annotations

from email import message_from_bytes
from typing import Any, Dict

import pytest

from zvenoai import AsyncZvenoAI, ZvenoAI
from zvenoai.errors import NotFoundError

FILE = {
    "id": "file_1",
    "object": "file",
    "bytes": 5,
    "created_at": 1766000000,
    "filename": "a.txt",
    "purpose": "user_data",
    "status": "processed",
}
CONTAINER = {
    "id": "cntr_1",
    "object": "container",
    "name": "report",
    "created_at": 1,
    "status": "expired",
    "last_active_at": 1,
    "expires_after": {"anchor": "last_active_at", "minutes": 20},
}
CONTAINER_FILE = {
    "id": "cfile_1",
    "object": "container.file",
    "container_id": "cntr_1",
    "bytes": 5,
    "created_at": 1766000000,
    "path": "/home/a.txt",
    "source": "user",
}


def form_parts(request: Dict[str, Any]) -> Dict[str, Any]:
    """Части multipart-тела по имени поля."""
    head = f"Content-Type: {request['headers']['content-type']}\r\n\r\n".encode()
    message = message_from_bytes(head + request["raw"])
    return {part.get_param("name", header="content-disposition"): part for part in message.get_payload()}


@pytest.fixture
def client(server):
    return ZvenoAI(api_key="k", base_url=server.url, max_retries=0)


def check_upload(server) -> None:
    parts = form_parts(server.last)
    assert parts["file"].get_filename() == "a.txt"
    assert parts["file"].get_payload(decode=True) == b"hello"
    assert parts["expires_after[anchor]"].get_payload() == "created_at"
    assert parts["expires_after[seconds]"].get_payload() == "3600"


def test_upload_sends_file_and_expiry(server, client):
    server.on("POST", "/v1/files", FILE)
    file = client.files.upload(
        file=("a.txt", b"hello", "text/plain"), expires_after_anchor="created_at", expires_after_seconds=3600
    )
    assert file.filename == "a.txt"
    check_upload(server)


def test_upload_accepts_a_path(server, client, tmp_path):
    server.on("POST", "/v1/files", FILE)
    path = tmp_path / "отчёт.txt"
    path.write_bytes(b"hello")
    client.files.upload(file=path)
    assert 'filename="отчёт.txt"'.encode() in server.last["raw"]
    assert form_parts(server.last)["file"].get_payload(decode=True) == b"hello"


async def test_async_upload_sends_file_and_expiry(server):
    server.on("POST", "/v1/files", FILE)
    client = AsyncZvenoAI(api_key="k", base_url=server.url, max_retries=0)
    await client.files.upload(
        file=("a.txt", b"hello", "text/plain"), expires_after_anchor="created_at", expires_after_seconds=3600
    )
    check_upload(server)


def test_download_content_byte_for_byte(server, client):
    data = bytes([0, 255, 10, 13, 128])
    server.on("GET", "/v1/files/file_1/content", data)
    assert b"".join(client.files.get_content("file_1")) == data


def test_container_lifecycle(server, client):
    server.on("POST", "/v1/containers", CONTAINER)
    server.on("POST", "/v1/containers/cntr_1/files", CONTAINER_FILE)
    server.on("POST", "/v1/containers/cntr_1/files/cfile_1/promote", FILE)
    server.on("DELETE", "/v1/containers/cntr_1", {"id": "cntr_1", "object": "container.deleted", "deleted": True})

    container = client.containers.create(name="report")
    assert server.last["json"] == {"name": "report"}
    added = client.containers.files.upload(container.id, file_id="file_1")
    assert added.path == "/home/a.txt"
    assert form_parts(server.last)["file_id"].get_payload() == "file_1"
    assert client.containers.files.promote(container.id, added.id).id == "file_1"
    assert client.containers.delete(container.id).deleted is True


def test_container_files_page_and_not_found(server, client):
    server.on(
        "GET",
        "/v1/containers/cntr_1/files",
        {"object": "list", "data": [CONTAINER_FILE], "has_more": True, "first_id": "cfile_1", "last_id": "cfile_1"},
    )
    page = client.containers.files.list("cntr_1", limit=1, after="cfile_0")
    assert server.last["query"] == "limit=1&after=cfile_0"
    assert page.has_more is True
    with pytest.raises(NotFoundError):
        client.containers.get("cntr_2")


def test_container_reads_and_deletes_reach_their_urls(server, client):
    data = bytes([0, 255, 10, 13, 128])
    server.on("GET", "/v1/containers", {"object": "list", "data": [CONTAINER], "has_more": False})
    server.on("GET", "/v1/containers/cntr_1/files/cfile_1", CONTAINER_FILE)
    server.on("GET", "/v1/containers/cntr_1/files/cfile_1/content", data)
    server.on(
        "DELETE",
        "/v1/containers/cntr_1/files/cfile_1",
        {"id": "cfile_1", "object": "container.file.deleted", "deleted": True},
    )

    assert [container.id for container in client.containers.list().data] == ["cntr_1"]
    assert client.containers.files.get("cntr_1", "cfile_1").path == "/home/a.txt"
    assert b"".join(client.containers.files.get_content("cntr_1", "cfile_1")) == data
    assert client.containers.files.delete("cntr_1", "cfile_1").deleted is True
