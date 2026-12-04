"""Rebuild reported tables from saved files. Standard library only; no model/API calls."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import re
import string

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "output_protocol_rerun_test"
OUT = ROOT / "reproduced"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def table(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_table(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def normalize(text):
    text = "".join(c for c in text.lower() if c not in string.punctuation)
    return re.sub(r"\b(a|an|the)\b", " ", text).split()


def f1(row):
    prediction = Counter(normalize(row["answer"]))
    values = []
    for answer in row["references"]:
        reference = Counter(normalize(answer))
        common = sum((prediction & reference).values())
        values.append(2 * common / (sum(prediction.values()) + sum(reference.values())) if common else 0.)
    return max(values)


def main():
    OUT.mkdir(exist_ok=True)
    manifest = load(ROOT / "documentation/original_artifact_sha256.json")
    for name, sha in manifest.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, f"Original artifact changed: {name}"
    rows = [json.loads(line) for line in (DATA / "results.jsonl").read_text(encoding="utf-8").splitlines()]
    sample = load(DATA / "sample.json")
    config = load(DATA / "evaluation_config.json")
    execution_hash = digest(config)
    assert len(rows) == len({(r['split'], r['condition'], r['pid'], r['qid']) for r in rows}) == 530
    assert config["revision"] == digest(load(DATA / "run_config.json"))
    assert load(DATA / "dev_complete.json")["evaluation_hash"] == execution_hash
    assert load(DATA / "test_config.json")["evaluation_hash"] == execution_hash
    for first, second in [("train", "dev"), ("train", "test"), ("dev", "test")]:
        assert not {q["pid"] for q in sample[first]} & {q["pid"] for q in sample[second]}
    for split, methods in [("train", ["oracle", "no_context"]), ("dev", ["fixed", "semantic", "agentic"]), ("test", ["fixed", "semantic", "agentic"])]:
        expected = {(q["pid"], q["qid"]) for q in sample[split]}
        for method in methods:
            subset = [r for r in rows if r["split"] == split and r["condition"] == method]
            assert {(r["pid"], r["qid"]) for r in subset} == expected
    indexes, sources = {}, {}
    for path in (DATA / "chunks").rglob("*.json"):
        index = load(path)
        chunks = index["chunks"]
        assert len({c["chunk_id"] for c in chunks}) == len(chunks)
        chars = ["\n"] * max(c["end"] for c in chunks)
        for chunk in chunks:
            assert len(chunk["text"]) == chunk["end"] - chunk["start"]
            assert 0 < chunk["tokens"] <= (256 if index["method"] == "fixed" or chunk["fallback_status"] else 384)
            chars[chunk["start"]:chunk["end"]] = chunk["text"]
        text = "".join(chars)
        assert hashlib.sha256(text.encode()).hexdigest() == index["source_sha256"]
        for a, b in zip(chunks, chunks[1:]):
            assert a["end"] <= b["start"]
            assert a["section_id"] != b["section_id"] or a["end"] == b["start"]
        pid = index["paper_id"]
        assert pid not in sources or sources[pid] == text
        sources[pid] = text
        indexes[index["method"], pid] = {c["chunk_id"]: c for c in chunks}
    for row in rows:
        assert row["evaluation_hash"] == execution_hash
        assert abs(f1(row) - row["f1"]) < 1e-12
        assert row["status"] == "ok" and row["answer"].strip()
        assert 0 <= row["context_tokens"] <= 1536 and 0 <= row["coverage"] <= 1
        assert row["recovered"] == (row["coverage"] == 1)
        checkpoint = DATA / "answers" / row["split"] / row["condition"] / (digest([row["pid"], row["qid"]]) + ".json")
        assert load(checkpoint) == row
        if row["condition"] in ("fixed", "semantic", "agentic"):
            chunks = indexes[row["condition"], row["pid"]]
            assert len(row["ranked_chunk_ids"]) == len(chunks) and set(row["ranked_chunk_ids"]) == set(chunks)
            assert row["packed"] == sorted(row["packed"], key=lambda p: p["start"])
            for span in row["packed"]:
                chunk = chunks[span["chunk_id"]]
                assert chunk["start"] == span["start"] < span["end"] <= chunk["end"]
            context = "\n\n".join(
                f"[Passage {i} | {chunks[p['chunk_id']]['section']}]\n" + sources[row["pid"]][p["start"]:p["end"]]
                for i, p in enumerate(row["packed"], 1))
            assert row["prompt"] == f"Passages:\n{context}\n\nQuestion: {row['question']}\nAnswer:"
        elif row["condition"] == "no_context":
            assert not row["packed"] and not row["ranked_chunk_ids"] and row["context_tokens"] == 0
    for split in ("dev", "test"):
        summary = []
        saved = {r["condition"]: r for r in table(DATA / f"summary_{split}.csv")}
        for method in ("fixed", "semantic", "agentic"):
            group = [r for r in rows if r["split"] == split and r["condition"] == method]
            result = dict(method=method, questions=len(group), papers=len({r['pid'] for r in group}),
                          answer_f1_100=100 * sum(r['f1'] for r in group) / len(group),
                          evidence_coverage_percent=100 * sum(r['coverage'] for r in group) / len(group),
                          complete_recovery_percent=100 * sum(r['recovered'] for r in group) / len(group))
            for target, original, scale in [("answer_f1_100", "f1", 1), ("evidence_coverage_percent", "coverage", 100), ("complete_recovery_percent", "recovered", 100)]:
                assert abs(result[target] - float(saved[method][original]) * scale) < 1e-10
            summary.append(result)
        write_table(f"summary_{split}.csv", summary)
    key = {r["item"]: r for r in table(ROOT / "review/review_key.csv")}
    lookup = {(r['qid'], r['condition']): r for r in rows if r['split'] == 'test'}
    for item in table(ROOT / "review/review_sheet.csv"):
        original = lookup[key[item['item']]['qid'], key[item['item']]['condition']]
        assert all(item[k] == original[k] for k in ('question', 'prompt', 'answer'))
    final = table(ROOT / "review/final_team_ratings.csv")
    assert len(final) == len({r['item'] for r in final}) == 30
    expected_na = {'8', '14', '21'}
    for name in ('Kevin', 'Miky'):
        ratings = {r['item']: r for r in table(ROOT / f"review/ratings_{name}.csv")}
        for row in final:
            assert row['correct'] in (('NA',) if row['item'] in expected_na else ('0', '1'))
            assert row['supported'] in ('0', '1')
            assert all(row[k] == ratings[row['item']][k] for k in ('correct', 'supported'))
            assert row['qid'] == key[row['item']]['qid'] and row['condition'] == key[row['item']]['condition']
    review_summary = []
    for method in ('fixed', 'semantic', 'agentic'):
        group = [r for r in final if r['condition'] == method]
        assessable = [r for r in group if r['correct'] != 'NA']
        review_summary.append(dict(method=method, reviewed=len(group), correctness_assessable=len(assessable),
            correct=sum(r['correct'] == '1' for r in assessable), supported=sum(r['supported'] == '1' for r in group),
            correct_and_supported=sum(r['correct'] == r['supported'] == '1' for r in assessable),
            supported_but_incorrect=sum(r['correct'] == '0' and r['supported'] == '1' for r in assessable)))
    write_table('team_review_summary.csv', review_summary)
    exceptions = []
    for path in sorted((DATA / 'boundaries').glob('*.json')):
        record = load(path)
        actual = sum(record['usage'].get(k, 0) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
        if actual > 12000:
            exceptions.append(dict(paper_id=path.stem, preliminary_input_tokens=record['counted_input_tokens'],
                metered_input_tokens=actual, input_cap=12000, excess_tokens=actual-12000,
                saved_within_cap=record['within_cap'], counted_within_cap=record['counted_input_tokens'] <= 12000,
                metered_within_12000=False,
                affected_test_questions=sum(q['pid'] == path.stem for q in sample['test'])))
    assert len(exceptions) == 1 and exceptions[0]['paper_id'] == '1908.07721' and exceptions[0]['metered_input_tokens'] == 12083
    write_table('input_count_audit.csv', exceptions)
    status = dict(verified_answer_rows=530, answer_f1_recomputed=True, chunk_sources_and_prompts_verified=True,
        original_artifacts_sha256_verified=len(manifest), input_count_discrepancy_count=len(exceptions),
        context_tokens_independently_retokenized=False, evidence_coverage_numerators_independently_recomputed=False,
        independent_blind_review_agreement_measured=False,
        note='Recorded context counts and evidence metrics checked for bounds/consistency; original pinned source data and tokenizers are needed for full independent metric reconstruction.')
    (OUT / 'verification.json').write_text(json.dumps(status, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(status, indent=2))
    print('Wrote reproduced summaries, team-review summary and input-count audit table.')


if __name__ == '__main__':
    main()
