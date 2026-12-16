"""Isolate SMTP and verify injection and secure adapter behavior."""
from unittest.mock import patch

import pytest

from app.notifiers import EmailNotifier, StubNotifier
from app.report_generator import generate_report


def test_notifier_receives_complete_report():
    stub = StubNotifier()
    report = generate_report(
        [dict(name="Sample", price=100, qty=2)], "retail",
        log_writer=lambda total: None, printer=lambda message: None, notifier=stub,
    )
    assert stub.reports == [report]
    report["lines"].append("caller mutation")
    assert stub.reports[0]["lines"] == ["Sample: 240.00"]


@pytest.mark.parametrize("starttls", [False, True])
def test_smtp_message(starttls):
    with patch("app.notifiers.smtplib.SMTP") as smtp:
        smtp_session = smtp.return_value.__enter__.return_value
        config = {"username": "demo", "password": "test-not-a-secret"} if starttls else {}
        EmailNotifier("localhost", 2525, "sales@example.test", "qa@example.test",
                      starttls=starttls, **config).notify({"lines": ["Sample: 240.00"], "total": 240})
        smtp.assert_called_once_with("localhost", 2525, timeout=5)
        msg = smtp_session.send_message.call_args.args[0]
        assert msg["To"] == "qa@example.test"
        assert msg["From"] == "sales@example.test"
        assert msg["Subject"] == "Sales report"
        assert msg.get_content() == "Sample: 240.00\nTotal: 240\n"
        assert smtp_session.starttls.called is starttls
        assert smtp_session.login.called is starttls


@pytest.mark.parametrize("tls,password", [(False, "demo"), (True, None)])
def test_does_not_authenticate_insecurely(tls, password):
    notifier = EmailNotifier("localhost", 2525, "a@example.test", "b@example.test",
                             starttls=tls, username="person", password=password)
    with pytest.raises(ValueError, match="requires TLS"):
        notifier.notify({"lines": [], "total": 0})
