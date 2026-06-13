import sys
import types
from datetime import datetime

from alarm_clock.clock import Alarm
from alarm_clock.notifier import Notifier


def test_notify_prints_alarm_when_sound_is_disabled(capsys) -> None:
    notifier = Notifier(sound_enabled=False)
    alarm = Alarm("abc123", datetime(2026, 6, 12, 10, 0), "Wake up")

    notifier.notify(alarm)

    output = capsys.readouterr().out
    assert "ALARM" in output
    assert "Wake up" in output