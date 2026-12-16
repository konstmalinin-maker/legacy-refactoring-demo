"""Injectable notification ports and SMTP adapter, with no external mail by default."""
import smtplib
import ssl
from abc import ABC, abstractmethod
from copy import deepcopy
from dataclasses import dataclass
from email.message import EmailMessage


class ReportNotifier(ABC):
    @abstractmethod
    def notify(self, report: dict) -> None:
        """Notify a receiver about the completed report."""


@dataclass
class EmailNotifier(ReportNotifier):
    host: str
    port: int
    sender: str
    recipient: str
    starttls: bool = True
    username: str | None = None
    password: str | None = None

    def notify(self, report: dict) -> None:
        if self.username is not None and (not self.starttls or self.password is None):
            raise ValueError("SMTP authentication requires TLS and a configured password")
        message = EmailMessage()
        message["From"] = self.sender
        message["To"] = self.recipient
        message["Subject"] = "Sales report"
        message.set_content("\n".join(report["lines"]) + f"\nTotal: {report['total']}")
        with smtplib.SMTP(self.host, self.port, timeout=5) as session:
            if self.starttls:
                session.starttls(context=ssl.create_default_context())
            if self.username is not None:
                session.login(self.username, self.password)
            session.send_message(message)


class StubNotifier(ReportNotifier):
    def __init__(self) -> None:
        self.reports: list[dict] = []

    def notify(self, report: dict) -> None:
        self.reports.append(deepcopy(report))
