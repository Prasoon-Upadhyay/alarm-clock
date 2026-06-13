from datetime import datetime, timedelta

import pytest

from alarm_clock.literals import CommandType
from alarm_clock.parser import CommandParser


NOW = datetime(2026, 6, 13, 10, 0)


def test_parse_absolute_time() -> None:
    command, arguments = CommandParser().parse(
        'add 18:30 -m "Wrap up"',
        NOW,
    )

    assert command is CommandType.ADD
    assert arguments == {
        "trigger_at": datetime(2026, 6, 13, 18, 30),
        "message": "Wrap up",
    }


def test_parse_past_absolute_time_as_tomorrow() -> None:
    _, arguments = CommandParser().parse("add 09:00", NOW)

    assert arguments["trigger_at"] == datetime(2026, 6, 14, 9, 0)


def test_parse_relative_time() -> None:
    _, arguments = CommandParser().parse("add -r 1h30m", NOW)

    assert arguments["trigger_at"] == NOW + timedelta(hours=1, minutes=30)
    assert "message" not in arguments


def test_parse_cancel_ignores_trailing_words() -> None:
    command, arguments = CommandParser().parse(
        "cancel abc123 I like bananas",
        NOW,
    )

    assert command is CommandType.CANCEL
    assert arguments == {"alarm_id": "abc123"}


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "unknown",
        "add",
        "add -r",
        "add -r 0s",
        "add -r 1h2h",
        "add 25:00",
        "add -r 10s -m",
    ],
)
def test_reject_invalid_commands(raw: str) -> None:
    with pytest.raises(ValueError):
        CommandParser().parse(raw, NOW)

