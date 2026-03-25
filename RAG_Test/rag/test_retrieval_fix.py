from retriever import KeywordRetriever
from service import RagService


def test_keyword_tokenize_extracts_login_bigram() -> None:
    retriever = KeywordRetriever()
    tokens = retriever.tokenize("详细说明这个项目如何实现的登录")
    assert "登录" in tokens


def test_expand_retrieval_queries_contains_login() -> None:
    queries = RagService._expand_retrieval_queries("详细说明这个项目如何实现的登录")
    assert "登录" in queries


def test_filter_vector_hits_drops_zero_scores() -> None:
    hits = [
        {"score": 0.0, "path": "a", "chunk_id": "1", "text": "noise"},
        {"score": 0.049, "path": "b", "chunk_id": "2", "text": "noise"},
        {"score": 0.12, "path": "c", "chunk_id": "3", "text": "good"},
    ]
    kept = RagService._filter_vector_hits(hits, min_score=0.05)
    assert len(kept) == 1
    assert kept[0]["chunk_id"] == "3"


def test_merge_query_not_polluted_by_previous_topic() -> None:
    svc = RagService(".")
    history = [
        {"role": "user", "content": "详细说明这个项目如何实现的登录"},
        {"role": "assistant", "content": "..."},
    ]
    merged = svc._merge_query("这个项目里面如何接入的Ai", history)
    assert merged == "这个项目里面如何接入的Ai"


def test_merge_query_uses_previous_turn_for_explicit_followup() -> None:
    svc = RagService(".")
    history = [
        {"role": "user", "content": "这个项目里面如何接入的Ai"},
        {"role": "assistant", "content": "..."},
    ]
    merged = svc._merge_query("继续展开", history)
    assert "继续展开" in merged
    assert "这个项目里面如何接入的Ai" in merged

