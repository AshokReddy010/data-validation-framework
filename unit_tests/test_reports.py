"""The report and the alert: what a person sees when a day does not reconcile."""
import json
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import make_chart  # noqa: E402
import run_checks  # noqa: E402


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    """A validation database with one clean day and one break, in a throwaway folder."""
    con = duckdb.connect(str(tmp_path / "validation.duckdb"))
    con.execute(
        "create table check_results as select * from (values "
        "(date '2026-08-10', 'billing', 'ok', 0, 0.0, null), "
        "(date '2026-08-11', 'billing', 'break', -200, -502825.44, 'missing_day: the whole day is missing'), "
        "(date '2026-08-11', 'client_feed', 'ok', 0, 0.0, null)"
        ") t(check_date, source, status, count_diff, amount_diff, reasons)"
    )
    con.execute(
        "create table recon_exceptions as select * from (values "
        "(date '2026-08-11', 'billing', 'T1', 'missing'), (date '2026-08-11', 'billing', 'T2', 'missing')"
        ") t(check_date, source, txn_id, reason)"
    )
    con.close()
    monkeypatch.setattr(run_checks, "ROOT", tmp_path)
    monkeypatch.setattr(run_checks, "REPORTS", tmp_path / "reports")
    monkeypatch.setattr(make_chart, "ROOT", tmp_path)
    return tmp_path


def test_report_names_the_break_and_its_reason(workspace):
    report, breaks = run_checks.write_reports()
    assert len(breaks) == 1
    assert "- Breaks: 1" in report and "- Records behind the breaks: 2" in report
    assert "| 2026-08-11 | billing | -200 | -502,825.44 | missing_day: the whole day is missing |" in report
    saved = pd.read_csv(workspace / "reports" / "check_results.csv")
    assert len(saved) == 3
    assert (workspace / "reports" / "summary.md").read_text() == report


def test_alert_goes_to_the_job_summary_and_the_webhook(workspace, monkeypatch):
    report, breaks = run_checks.write_reports()
    summary = workspace / "step_summary.md"
    sent = {}

    def fake_urlopen(request, timeout):
        sent["body"] = json.loads(request.data)
        sent["url"] = request.full_url

    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "https://hooks.example.test/alert")
    monkeypatch.setattr(run_checks.urllib.request, "urlopen", fake_urlopen)
    run_checks.alert(report, breaks)
    assert summary.read_text() == report
    assert sent["url"] == "https://hooks.example.test/alert"
    assert sent["body"]["text"].startswith("Data validation: 1 source-day breaks")


def test_no_webhook_call_when_everything_reconciles(workspace, monkeypatch):
    report, breaks = run_checks.write_reports()
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "https://hooks.example.test/alert")
    monkeypatch.setattr(run_checks.urllib.request, "urlopen", lambda *a, **k: pytest.fail("no alert expected"))
    run_checks.alert(report, breaks.iloc[0:0])


def test_chart_is_drawn_from_the_results(workspace):
    run_checks.write_reports()
    make_chart.main()
    figures = list((workspace / "reports" / "figures").glob("*.png"))
    assert figures and figures[0].stat().st_size > 10_000
