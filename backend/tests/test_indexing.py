import httpx
import pytest
from sqlalchemy import select

from app import indexing
from app.models import Poem, PoemEmbedding
from tests.factories import make_user, signed_in


@pytest.fixture
def amal(db):
    user = make_user("amal")
    db.add(user)
    db.commit()
    return user


def entries(db):
    rows = db.execute(select(PoemEmbedding.poem_id, PoemEmbedding.content_hash))
    return dict(rows.all())


def publish(api, user, title="Kettle", body="Steam."):
    response = api.post("/api/poems", json={"title": title, "body": body}, headers=signed_in(user))
    assert response.status_code == 201
    return response.json()["id"]


def ollama_is_down(monkeypatch):
    def fail(text, timeout=10):
        raise indexing.ModelUnavailable("connection refused")

    monkeypatch.setattr(indexing, "embed", fail)


def test_a_new_poem_is_indexed(api, db, amal, embedded):
    poem_id = publish(api, amal)

    assert list(entries(db)) == [poem_id]
    assert embedded == ["search_document: Kettle\n\nSteam."]


def test_an_edit_replaces_the_entry(api, db, amal):
    poem_id = publish(api, amal)
    before = entries(db)[poem_id]

    api.patch(f"/api/poems/{poem_id}", json={"body": "Rain."}, headers=signed_in(amal))

    assert entries(db)[poem_id] != before


def test_saving_the_same_text_does_not_embed_again(api, amal, embedded):
    poem_id = publish(api, amal)

    api.patch(f"/api/poems/{poem_id}", json={"body": "Steam."}, headers=signed_in(amal))

    assert len(embedded) == 1


def test_deleting_a_poem_removes_its_entry(api, db, amal):
    poem_id = publish(api, amal)

    api.delete(f"/api/poems/{poem_id}", headers=signed_in(amal))

    assert entries(db) == {}


def test_publishing_works_without_ollama(api, db, amal, monkeypatch):
    ollama_is_down(monkeypatch)

    publish(api, amal)

    assert entries(db) == {}


def test_the_command_indexes_missing_and_outdated_poems_only(api, db, amal):
    current = publish(api, amal)
    missing = Poem(author=amal, title="Folded Map", body="A crease.")
    db.add(missing)
    db.commit()
    outdated = publish(api, amal, "Stairs")
    db.get(Poem, outdated).body = "Changed while Ollama was off."
    db.commit()

    assert indexing.index_outdated(db) == 2
    assert set(entries(db)) == {current, missing.id, outdated}
    assert indexing.index_outdated(db) == 0


@pytest.mark.parametrize(
    "response",
    [httpx.Response(404), httpx.Response(200, json={}), httpx.Response(200, json={"embeddings": [[1]]})],
)
def test_an_unusable_answer_from_ollama_is_reported(real_embed, monkeypatch, response):
    response.request = httpx.Request("POST", "http://ollama.test")
    monkeypatch.setattr(httpx, "post", lambda *args, **options: response)

    with pytest.raises(indexing.ModelUnavailable):
        real_embed("text")


def test_ollama_is_sent_the_search_model_and_the_text(real_embed, monkeypatch):
    sent = {}

    def post(url, json, **options):
        sent.update(url=url, **json)
        embedding = [0.5] * indexing.EMBEDDING_SIZE
        return httpx.Response(200, json={"embeddings": [embedding]}, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)

    assert real_embed("text") == [0.5] * indexing.EMBEDDING_SIZE
    assert sent["url"].endswith("/api/embed")
    assert (sent["model"], sent["input"]) == (indexing.EMBEDDING_MODEL, "text")
