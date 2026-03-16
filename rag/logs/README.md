# RAG Logs

This folder stores RAG chat logs for postmortem review.

## File naming
- `rag_chat_<record_id>_<YYYYMMDD>.jsonl`

## Format
Each line is one JSON event with fields:
- `timestamp`
- `record_id`
- `message`
- `history` (trimmed recent rounds)
- `answer`
- `meta` (query/doc_count/chunk_count/index_status/retrieval_breakdown)
- `retrieval.contexts` (RAG retrieved chunks with path/source/score/text)
- `retrieval.breakdown` (vector/graph/keyword/final counts)
- `index_status` (whether project index rebuilt and backend status)

## Notes
- Logging is best-effort and should not break chat flow.
- Logs may contain source code snippets and should be handled carefully.
