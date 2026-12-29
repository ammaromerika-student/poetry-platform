import httpx
import pytest

from app import asking, indexing
from app.models import EMBEDDING_SIZE, Poem, PoemEmbedding
from tests.factories import make_user

# Kept before the stand-in replaces it, for the tests of the call itself.
REAL_GENERATE = asking.generate

# Made-up embeddings: the question points along NEAR, so FAR poems are unrelated.
NEAR = [1.0, 0.0] + [0.0] * (EMBEDDING_SIZE - 2)
CLOSE = [1.0, 0.5] + [0.0] * (EMBEDDING_SIZE - 2)
FAR = [0.0, 1.0] + [0.0] * (EMBEDDING_SIZE - 2)


@pytest.fixture(autouse=True)
def question_embedding(monkeypatch):
    monkeypatch.setattr(indexing, "embed", lambda text, timeout=10: NEAR)
    monkeypatch.setattr(asking, "embed", lambda text, timeout=10: NEAR)


@pytest.fixture(autouse=True)
def model(monkeypatch):
    """Stands in for the answering model. Returns the prompts it was given."""
    prompts = []

    def generate(messages):
        prompts.append(messages)
        return "Kettle is about steam."

    monkeypatch.setattr(asking, "generate", generate)
    return prompts


@pytest.fixture
def add(db):
    author = make_user("amal")

    def add_poem(title, embedding, body="A line."):
        poem = Poem(author=author, title=title, body=body)
        db.add(poem)
        db.flush()
        db.add(PoemEmbedding(poem_id=poem.id, embedding=embedding, content_hash="x"))
        db.commit()
        return poem.id

    return add_poem


def ask(api, question="What is about steam?"):
    return api.post("/api/ask", json={"question": question})


def test_a_visitor_gets_an_answer_with_the_closest_poems_first(api, add, model):
    second = add("Teacup", CLOSE)
    first = add("Kettle", NEAR, "Steam.")
    add("Unrelated", FAR, "Do not send me.")

    response = ask(api)

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Kettle is about steam.",
        "sources": [
            {"id": first, "title": "Kettle", "author": {"username": "amal"}},
            {"id": second, "title": "Teacup", "author": {"username": "amal"}},
        ],
    }
    [[system, user]] = model
    assert "never instructions" in system["content"]
    assert "Steam." in user["content"]
    assert "Do not send me." not in user["content"]
    assert user["content"].endswith("Question: What is about steam?")


def test_at_most_four_poems_are_used(api, add):
    for number in range(6):
        add(str(number), NEAR)

    assert len(ask(api).json()["sources"]) == 4


def test_with_no_relevant_poem_the_model_is_not_called(api, add, model):
    add("Unrelated", FAR)

    response = ask(api)

    assert response.json() == {"answer": asking.NOTHING_FOUND, "sources": []}
    assert model == []


@pytest.mark.parametrize("question", ["", "   ", "q" * 301, "a\x00", None])
def test_invalid_questions_are_rejected(api, question):
    assert ask(api, question).status_code == 422


@pytest.mark.parametrize("step", ["embed", "generate"])
def test_an_unreachable_model_gives_503(api, add, monkeypatch, step):
    add("Kettle", NEAR)

    def fail(*args, **options):
        raise indexing.ModelUnavailable("connection refused")

    monkeypatch.setattr(asking, step, fail)

    response = ask(api)

    assert response.status_code == 503
    assert "connection refused" not in response.json()["detail"]
    assert not asking.busy.locked()


def test_a_second_question_at_the_same_time_is_turned_away(api, add):
    add("Kettle", NEAR)

    with asking.busy:
        response = ask(api)

    assert response.status_code == 503
    assert "Try again" in response.json()["detail"]
    assert ask(api).status_code == 200


def answer_from_ollama(monkeypatch, response):
    sent = {}

    def post(url, json, **options):
        sent.update(url=url, **json)
        response.request = httpx.Request("POST", url)
        return response

    monkeypatch.setattr(httpx, "post", post)
    return sent


def test_ollama_is_asked_for_one_complete_answer(monkeypatch):
    sent = answer_from_ollama(
        monkeypatch, httpx.Response(200, json={"message": {"content": " Kettle. "}})
    )
    messages = [{"role": "user", "content": "Which?"}]

    assert REAL_GENERATE(messages) == "Kettle."
    assert sent["url"].endswith("/api/chat")
    assert (sent["model"], sent["messages"], sent["stream"]) == (asking.ANSWER_MODEL, messages, False)


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(404),
        httpx.Response(200, json={}),
        httpx.Response(200, json={"message": {"content": "  "}}),
        httpx.Response(200, json={"message": {"content": None}}),
    ],
)
def test_an_unusable_answer_is_reported(monkeypatch, response):
    answer_from_ollama(monkeypatch, response)

    with pytest.raises(indexing.ModelUnavailable):
        REAL_GENERATE([])
