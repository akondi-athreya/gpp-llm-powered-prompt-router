import json

from app.logger import append_route_log


def test_append_route_log_creates_valid_json_line(tmp_path):
    log_file = tmp_path / "route_log.jsonl"

    append_route_log(
        intent="code",
        confidence=0.91,
        user_message="how do i sort a list?",
        final_response="Use sorted with a key function.",
        log_file=log_file,
    )

    assert log_file.exists()
    lines = log_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1

    entry = json.loads(lines[0])
    for key in ("intent", "confidence", "user_message", "final_response"):
        assert key in entry

    assert entry["intent"] == "code"
    assert entry["confidence"] == 0.91


def test_append_route_log_appends_multiple_entries(tmp_path):
    log_file = tmp_path / "route_log.jsonl"

    append_route_log(
        intent="data",
        confidence=0.88,
        user_message="what is median",
        final_response="Median is the middle value.",
        log_file=log_file,
    )
    append_route_log(
        intent="writing",
        confidence=0.84,
        user_message="my paragraph is awkward",
        final_response="Focus on shorter sentences and active voice.",
        log_file=log_file,
    )

    lines = log_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2

    first = json.loads(lines[0])
    second = json.loads(lines[1])

    assert first["intent"] == "data"
    assert second["intent"] == "writing"
