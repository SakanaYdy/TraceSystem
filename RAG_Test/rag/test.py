
"""RAG pipeline tests based on real project artifacts.

Run with:
    pytest RAG_Test/rag/test.py -q
"""

from __future__ import annotations

from pathlib import Path
import traceback
from typing import Dict, List, Tuple

from embedding import SimpleHashEmbedding
from service import RagService


THIS_DIR = Path(__file__).resolve().parent
TEST_DATA_DIR = THIS_DIR / "test_data"
TRACE_SYSTEM_DIR = THIS_DIR.parent.parent
REAL_RECORD_ID = "demo_record"

# Cache prepared docs/chunks so step2 can follow step1 output directly.
_PREPARED_CACHE: Dict[str, object] = {}


def _print_step(step: str, message: str) -> None:
	print(f"[{step}] {message}")


def _pipeline_workspace() -> tuple[Path, str]:
	"""Select one shared workspace+record_id used by all test steps."""
	cache_key = "pipeline_workspace"
	if cache_key in _PREPARED_CACHE:
		cached = _PREPARED_CACHE[cache_key]
		return cached  # type: ignore[return-value]

	candidates = [TRACE_SYSTEM_DIR, TEST_DATA_DIR]
	missing: List[str] = []
	for base_dir in candidates:
		output_file = base_dir / "output" / "feature_chain_index_docs.jsonl"
		uploads_dir = base_dir / "uploads"
		missing = []
		if not output_file.exists():
			missing.append(str(output_file))
		if not uploads_dir.exists():
			missing.append(str(uploads_dir))
		if missing:
			continue

		if (uploads_dir / REAL_RECORD_ID).is_dir():
			payload = (base_dir, REAL_RECORD_ID)
			_PREPARED_CACHE[cache_key] = payload
			return payload

		record_dirs = sorted([p for p in uploads_dir.iterdir() if p.is_dir()])
		if record_dirs:
			payload = (base_dir, record_dirs[0].name)
			_PREPARED_CACHE[cache_key] = payload
			return payload

		missing.append(f"no record folders under {uploads_dir}")

	assert False, (
		"Missing required artifacts in both TraceSystem and test_data. "
		f"Last checked missing list: {missing}"
	)


def _analysis_workspace() -> Path:
	"""Return the same workspace selected for the pipeline tests."""
	base_dir, _ = _pipeline_workspace()
	return base_dir


def _real_workspace() -> tuple[Path, str]:
	"""Backward-compatible alias for pipeline workspace."""
	return _pipeline_workspace()


def _prepare_index_chunks() -> Tuple[Path, str, List[dict], List[object], RagService]:
	"""Load docs and build chunks once from the selected workspace."""
	cache_key = "prepared"
	if cache_key in _PREPARED_CACHE:
		cached = _PREPARED_CACHE[cache_key]
		return cached  # type: ignore[return-value]

	base_dir, record_id = _pipeline_workspace()
	service = RagService(str(base_dir))
	docs = service._collect_documents(record_id)
	chunks = service.retriever.chunk_documents(docs)
	payload = (base_dir, record_id, docs, chunks, service)
	_PREPARED_CACHE[cache_key] = payload
	return payload


def test_step1_chunk_text_and_tokens() -> None:
	"""Step 1: collect docs and chunk once for downstream retrieval."""
	base_dir, _, docs, chunks, _ = _prepare_index_chunks()
	chunk_tags = sorted({c.chunk_tag for c in chunks})
	_print_step("step1", f"base_dir={base_dir}, docs={len(docs)}, chunks={len(chunks)}, tags={chunk_tags}")
	assert docs, "Step1 should load non-empty docs from feature_chain_index_docs.jsonl"
	assert chunks, "Step1 should prepare non-empty chunks for retrieval"

def test_step2_keyword_retrieve() -> None:
	"""Step 2: retrieve by reusing chunks prepared in step1 pipeline."""
	base_dir, _, docs, chunks, service = _prepare_index_chunks()
	out = service.retriever.retrieve("登录 login", chunks, top_k=5)
	print(f"Retrieved {len(out)} chunks for query '登录 login'")
	preview = [f"{x.get('path')}|score={x.get('score')}" for x in out[:3]]
	_print_step("step2", f"base_dir={base_dir}, docs={len(docs)}, chunks={len(chunks)}, hits={len(out)}, top={preview}")
	assert len(out) >= 3, "Step2 should retrieve multiple chunks for '登录 login'"



def test_step3_embedding_vector_shape() -> None:
	"""Step 3: embedding on real output text should be normalized."""
	base_dir = _analysis_workspace()
	index_text = (base_dir / "output" / "feature_chain_index_docs.jsonl").read_text(encoding="utf-8", errors="ignore")
	text = index_text[:3000] if index_text else ""

	embedder = SimpleHashEmbedding(dim=128)
	vec = embedder.embed(text)

	assert len(vec) == 128
	norm = sum(v * v for v in vec) ** 0.5
	_print_step("step3", f"embedding_dim={len(vec)}, norm={norm:.6f}")
	assert 0.99 <= norm <= 1.01


def test_step4_collect_and_prepare_chunks() -> None:
	"""Step 4: collect and prepare chunks from real artifacts."""
	base_dir, record_id = _real_workspace()
	service = RagService(str(base_dir))

	docs = service._collect_documents(record_id)
	_, chunks, digest = service._prepare_project_chunks(record_id)
	_print_step("step4", f"collected_docs={len(docs)}, prepared_chunks={len(chunks)}, digest={digest[:12]}...")
	assert docs, "Step4 should collect docs"
	assert chunks, "Step4 should prepare chunks"
	assert len(digest) == 64, "Step4 digest should be sha256 hex"

def test_step5_build_index_and_status() -> None:
	"""Step 5: index build should create index_meta for real artifacts."""
	base_dir, record_id = _real_workspace()
	service = RagService(str(base_dir))

	status = service.build_project_index(record_id, force=True)
	meta = service.get_index_status(record_id)
	_print_step(
		"step5",
		f"index_rebuilt={status.get('rebuilt')}, doc_count={status.get('doc_count')}, chunk_count={status.get('chunk_count')}, indexed={meta.get('indexed')}",
	)
	assert bool(status.get("rebuilt")), "Step5 should rebuild index when force=True"
	assert int(status.get("chunk_count") or 0) > 0, "Step5 should index non-zero chunks"
	assert bool(meta.get("indexed")), "Step5 index status should be indexed=True"


def test_step6_search_returns_contexts() -> None:
	"""Step 6: search should return contexts from real outputs."""
	base_dir, record_id = _real_workspace()
	service = RagService(str(base_dir))

	try:
		result = service.search(record_id=record_id, query="登录", top_k=5, force_reindex=True)
	except Exception as exc:
		_print_step("step6", f"search failed with error: {exc}")
		raise
	contexts = result.get("contexts") or []
	meta = result.get("meta") or {}
	_print_step("step6", f"contexts={len(contexts)}, retrieval_breakdown={meta.get('retrieval_breakdown')}")
	assert contexts, "Step6 search should return at least one context"
	assert isinstance(meta.get("retrieval_breakdown"), dict), "Step6 should provide retrieval breakdown"


def test_step7_chat_generates_answer_and_log() -> None:
	"""Step 7: chat should generate answer and log based on real artifacts."""
	base_dir, record_id = _real_workspace()
	service = RagService(str(base_dir))

	try:
		out = service.chat(record_id=record_id, message="登录流程在哪里", history=[], top_k=4)
	except Exception as exc:
		_print_step("step7", f"chat failed with error: {exc}")
		raise
	log_files = list((base_dir / "rag" / "logs").glob(f"rag_chat_{record_id}_*.jsonl"))
	answer_preview = str(out.get("answer", "")).replace("\n", " ")[:100]
	_print_step("step7", f"contexts={len(out.get('contexts') or [])}, logs={len(log_files)}, answer_preview={answer_preview}")
	assert out.get("answer"), "Step7 chat should return non-empty answer"
	assert isinstance(out.get("contexts"), list), "Step7 chat contexts should be a list"
	assert len(log_files) > 0, "Step7 should produce chat logs"


def test_step8_end_to_end_pipeline() -> None:
	"""Step 8: end-to-end flow from chunking to index/search/chat."""
	base_dir, record_id = _real_workspace()
	service = RagService(str(base_dir))

	# 1) Prepare chunks from current files.
	docs, chunks, digest = service._prepare_project_chunks(record_id)
	assert docs and chunks and digest, "Step8 should prepare docs/chunks/digest"

	# 2) Build index.
	index_status = service.build_project_index(record_id, force=True, prepared=(docs, chunks, digest))
	assert bool(index_status.get("rebuilt")), "Step8 index rebuild should succeed"
	
	# 3) Run retrieval query.
	search_result = service.search(record_id=record_id, query="登录", top_k=5, force_reindex=False)
	contexts = search_result.get("contexts") or []
	assert contexts, "Step8 search should return contexts"
	print(f"Step8 retrieved {len(contexts)} contexts for query '登录'")
	# 4) Run chat answer generation.
	chat_result = service.chat(record_id=record_id, message="请说明登录流程涉及哪些代码", history=[], top_k=5)
	answer = str(chat_result.get("answer") or "")
	assert answer.strip(), "Step8 chat should return answer text"
	assert "结论：" in answer, "Step8 answer should include a conclusion section"
	print(f"Step8 final answer preview: {answer}...")
	_print_step(
		"step8",
		f"docs={len(docs)}, chunks={len(chunks)}, contexts={len(contexts)}, answer_len={len(answer)}",
	)


if __name__ == "__main__":
	tests = [
		# test_step1_chunk_text_and_tokens,
		# test_step2_keyword_retrieve,
		# test_step3_embedding_vector_shape,
		# test_step4_collect_and_prepare_chunks,
		# test_step5_build_index_and_status,
		# test_step6_search_returns_contexts,
		# test_step7_chat_generates_answer_and_log,
		test_step8_end_to_end_pipeline,
	]
	print("Running RAG step tests with real artifacts...")
	failures = 0
	for case in tests:
		try:
			case()
			print(f"PASS: {case.__name__}")
		except Exception:
			failures += 1
			print(f"FAIL: {case.__name__}")
			print(traceback.format_exc())

	if failures:
		print(f"Completed with {failures} failing step(s).")
		raise SystemExit(1)

	print("All step tests passed.")
    