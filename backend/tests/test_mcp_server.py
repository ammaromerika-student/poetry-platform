"""The MCP tools, called by an MCP client, against the real API and the test database."""

import anyio
import httpx
import pytest
from fastapi.testclient import TestClient
from mcp.client import Client
from sqlalchemy import func, select

import mcp_server
from app import asking, indexing
from app.main import app
from app.models import EMBEDDING_SIZE, Poem
from app.security import hash_password
from tests.factories import make_user

PASSWORD = "a-test-password"


@pytest.fixture(autouse=True)
def signed_out(monkeypatch):
    """No test uses the account in a developer's own .env."""
    monkeypatch.setattr(mcp_server.settings, "poetry_email", "")
    monkeypatch.setattr(mcp_server.settings, "poetry_password", "")


@pytest.fixture
def tools(api, monkeypatch):
    """Sends the server's requests to the test API, with a new client for each."""
    monkeypatch.setattr(mcp_server, "api_client", lambda: TestClient(app))


@pytest.fixture
def amal(db):
    user = make_user("amal")
    user.password_hash = hash_password(PASSWORD)
    db.add(user)
    db.commit()
    return user


def sign_in(monkeypatch, user, password=PASSWORD):
    monkeypatch.setattr(mcp_server.settings, "poetry_email", user.email)
    monkeypatch.setattr(mcp_server.settings, "poetry_password", password)


def call(name, **arguments):
    async def run():
        async with Client(mcp_server.server) as client:
            return await client.call_tool(name, arguments)

    return anyio.run(run)


def answer(name, **arguments):
    result = call(name, **arguments)
    assert not result.is_error, result.content[0].text
    return result.structured_content


def error(name, **arguments):
    result = call(name, **arguments)
    assert result.is_error
    return result.content[0].text


def poem_count(db):
    return db.scalar(select(func.count()).select_from(Poem))


def add_poem(db, author, title, body="A line."):
    poem = Poem(author=author, title=title, body=body)
    db.add(poem)
    db.commit()
    return poem


def test_the_server_offers_its_tools_and_marks_the_write():
    async def run():
        async with Client(mcp_server.server) as client:
            return (await client.list_tools()).tools

    tools = {tool.name: tool.annotations.read_only_hint for tool in anyio.run(run)}

    assert tools == {
        "search_poems": True,
        "read_poem": True,
        "ask_poems": True,
        "create_poem": False,
    }


def test_search_finds_poems_and_cuts_long_text(tools, db, amal):
    add_poem(db, amal, "Kettle", "steam " * 50)
    add_poem(db, amal, "Folded Map")

    result = answer("search_poems", query="steam", author="amal")

    assert result["total"] == 1
    [poem] = result["poems"]
    assert poem["title"] == "Kettle"
    assert poem["author"] == "amal"
    assert poem["excerpt"] == ("steam " * 50)[:100]


def test_search_is_paginated(tools, db, amal):
    add_poem(db, amal, "First")
    add_poem(db, amal, "Second")

    result = answer("search_poems", limit=1, offset=1)

    assert result["total"] == 2
    assert [poem["title"] for poem in result["poems"]] == ["First"]


@pytest.mark.parametrize("arguments", [{"limit": 0}, {"limit": 51}, {"offset": -1}])
def test_search_rejects_bad_paging(tools, arguments):
    assert call("search_poems", **arguments).is_error


def test_read_returns_the_whole_poem(tools, db, amal):
    body = "  Indented,\n\n" + "long " * 50
    poem = add_poem(db, amal, "Kettle", body)

    result = answer("read_poem", poem_id=poem.id)

    assert result["body"] == body
    assert result["author"] == "amal"


def test_read_says_when_a_poem_is_missing(tools):
    assert "404: Poem not found." in error("read_poem", poem_id=999999)


def test_ask_returns_the_answer_and_its_sources(tools, db, amal, monkeypatch):
    monkeypatch.setattr(asking, "embed", lambda text: [1.0] * EMBEDDING_SIZE)
    monkeypatch.setattr(asking, "generate", lambda messages: "Kettle is about steam.")
    poem = add_poem(db, amal, "Kettle", "Steam.")
    indexing.index_poem(db, poem)

    result = answer("ask_poems", question="What is about steam?")

    assert result == {
        "answer": "Kettle is about steam.",
        "sources": [{"id": poem.id, "title": "Kettle", "author": "amal"}],
    }


def test_ask_says_when_asking_is_unavailable(tools, monkeypatch):
    def fail(text):
        raise indexing.ModelUnavailable("connection refused")

    monkeypatch.setattr(asking, "embed", fail)

    assert "503" in error("ask_poems", question="Anything?")


def test_a_signed_in_member_can_publish(tools, db, amal, monkeypatch):
    sign_in(monkeypatch, amal)

    result = answer("create_poem", title="Kettle", body="  Steam.")

    poem = db.get(Poem, result["id"])
    assert (poem.title, poem.body, poem.author_id) == ("Kettle", "  Steam.", amal.id)


def test_publishing_without_a_sign_in_creates_nothing(tools, db):
    assert "POETRY_EMAIL" in error("create_poem", title="Kettle", body="Steam.")
    assert poem_count(db) == 0


def test_publishing_with_a_wrong_password_creates_nothing(tools, db, amal, monkeypatch):
    sign_in(monkeypatch, amal, "wrong-password")

    message = error("create_poem", title="Kettle", body="Steam.")

    assert "401" in message
    assert "wrong-password" not in message
    assert poem_count(db) == 0


def test_publishing_rejected_input_says_which_field(tools, db, amal, monkeypatch):
    sign_in(monkeypatch, amal)

    message = error("create_poem", title="t" * 201, body="Steam.")

    assert "422: title:" in message
    assert poem_count(db) == 0


def test_each_request_closes_its_client(monkeypatch):
    # A real client with a made-up answer: TestClient does not record closing.
    answer_empty = httpx.MockTransport(
        lambda request: httpx.Response(200, json={"items": [], "total": 0})
    )
    client = httpx.Client(transport=answer_empty, base_url="http://api.test")
    monkeypatch.setattr(mcp_server, "api_client", lambda: client)

    answer("search_poems")

    assert client.is_closed


def test_an_unreachable_api_is_reported(monkeypatch):
    monkeypatch.setattr(mcp_server.settings, "poetry_api_url", "http://127.0.0.1:1")

    assert "Is the backend running?" in error("search_poems")
