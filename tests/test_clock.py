import threading
import time
from datetime import datetime, timedelta

import pytest

from alarm_clock.clock import Alarm, AlarmClock
from alarm_clock.notifier import Notifier


class RecordingNotifier(Notifier):
    def __init__(self) -> None:
        super().__init__(sound_enabled=False)
        self.alarms: list[Alarm] = []
        self.called = threading.Event()

    def notify(self, alarm: Alarm) -> None:
        self.alarms.append(alarm)
        self.called.set()


def test_add_and_list_alarms_chronologically() -> None:
    current = datetime.now()
    clock = AlarmClock(RecordingNotifier())

    later = clock.add_alarm(current + timedelta(hours=2), "Later")
    earlier = clock.add_alarm(current + timedelta(hours=1), "Earlier")

    assert clock.list_alarms() == [earlier, later]


def test_add_multiple_alarms_at_same_time() -> None:
    current = datetime.now()
    clock = AlarmClock(RecordingNotifier())
    trigger_at = current + timedelta(minutes=1)

    first = clock.add_alarm(trigger_at, "First")
    second = clock.add_alarm(trigger_at, "Second")

    assert set(clock.list_alarms()) == {first, second}


def test_add_alarm_generates_default_message() -> None:
    current = datetime.now()
    clock = AlarmClock(RecordingNotifier())

    alarm = clock.add_alarm(current + timedelta(minutes=1))

    assert alarm.message == f"Task-{alarm.id}"


def test_cancel_alarm_and_remove_empty_bucket() -> None:
    current = datetime.now()
    clock = AlarmClock(RecordingNotifier())
    alarm = clock.add_alarm(current + timedelta(minutes=1), "Cancel me")

    assert clock.cancel_alarm(alarm.id) is True
    assert clock.list_alarms() == []
    assert clock.cancel_alarm(alarm.id) is False


def test_reject_alarm_in_the_past() -> None:
    current = datetime.now()
    clock = AlarmClock(RecordingNotifier())

    with pytest.raises(ValueError, match="future"):
        clock.add_alarm(current, "Too late")


def test_pop_all_due_alarms() -> None:
    current = datetime.now()
    clock = AlarmClock(RecordingNotifier())
    first = clock.add_alarm(current + timedelta(seconds=1), "First")
    second = clock.add_alarm(current + timedelta(seconds=1), "Second")
    future = clock.add_alarm(current + timedelta(seconds=3), "Future")

    due = clock.pop_due_alarms(current + timedelta(seconds=2))

    assert set(due) == {first, second}
    assert clock.list_alarms() == [future]

