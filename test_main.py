import pytest
from main import parse_args, load_log, generate_average_report

def test_load_log_reads_file(tmp_path):
    test_file = tmp_path / "test.log"
    test_file.write_text('{"@timestamp": "2025-06-22T13:57:32+00:00", "url": "/api/test", "response_time": 0.1}\n')
    logs = load_log([str(test_file)])
    assert len(logs) == 1
    assert logs[0]["url"] == "/api/test"


def test_generate_average_report():
    logs = [
        {"url": "/api/a", "response_time": 0.1},
        {"url": "/api/a", "response_time": 0.3},
        {"url": "/api/b", "response_time": 0.5},
    ]
    report = generate_average_report(logs)
    assert any(row[0] == "/api/a" and row[1] == 2 for row in report)

