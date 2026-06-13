import threading
import uuid
from dataclasses import dataclass
from datetime import datetime

from alarm_clock.literals import Errors


@dataclass(frozen=True)
class Alarm:

    id: str
    trigger_at: datetime
    message: str


class AlarmClock:
    """Own alarms and notify them from a background scheduler thread."""

    def __init__(self, notifier) -> None:
        """Initialize an empty alarm schedule"""

        self.alarms: dict[datetime, list[Alarm]] = {}
        self.notifier = notifier
        self.condition = threading.Condition()
        self.running = False
        self.scheduler_thread: threading.Thread | None = None

    def start(self) -> None:
        """Start the scheduler thread for the clock"""

        with self.condition:
            if self.running:
                return

            self.running = True
            self.scheduler_thread = threading.Thread(
                target=self.run_scheduler,
                name="alarm-scheduler",
                daemon=True,
            )
            self.scheduler_thread.start()


    def add_alarm(self, trigger_at: datetime, message: str | None = None) -> Alarm:
        """Create and schedule a future alarm, with an optional message"""

        now = datetime.now()
        if trigger_at <= now:
            raise ValueError(Errors.ALARM_NOT_IN_FUTURE)

        alarm_id = uuid.uuid4().hex[:8]
        alarm_message = (
            message.strip()
            if message is not None and message.strip()
            else f"Task-{alarm_id}"
        )
        alarm = Alarm(
            id=alarm_id,
            trigger_at=trigger_at,
            message=alarm_message,
        )

        with self.condition:
            self.alarms.setdefault(trigger_at, []).append(alarm)
            self.condition.notify_all()

        return alarm


    def cancel_alarm(self, alarm_id: str) -> bool:
        """Remove a scheduled alarm by ID"""

        with self.condition:
            for trigger_at, alarms in list(self.alarms.items()):
                for index, alarm in enumerate(alarms):
                    if alarm.id != alarm_id:
                        continue

                    alarms.pop(index)
                    if not alarms:
                        del self.alarms[trigger_at]
                    self.condition.notify_all()
                    return True

        return False


    def list_alarms(self) -> list[Alarm]:
        """Return a list sorted on from the earliest to the latest triggering times of all pending alarms."""

        with self.condition:
            return sorted(
                (alarm for alarms in self.alarms.values() for alarm in alarms),
                key=lambda alarm: (alarm.trigger_at, alarm.id),
            )


    def stop(self) -> None:
        """Wake and stop the scheduler thread if it is running."""

        with self.condition:
            self.running = False
            self.condition.notify_all()

        if self.scheduler_thread:
            self.scheduler_thread.join()
            self.scheduler_thread = None


    def run_scheduler(self) -> None:
        """Wait for schedule changes i.e add/cancel/stop and notify every alarm once it becomes due."""

        while True:
            with self.condition:
                if not self.running:
                    return

                if not self.alarms:
                    self.condition.wait()
                    continue

                now = datetime.now()
                next_trigger_at = min(self.alarms)
                remaining = (next_trigger_at - now).total_seconds()
                if remaining > 0:
                    self.condition.wait(timeout=remaining)
                    continue

                due_alarms = self.pop_due_alarms(now)

            for alarm in due_alarms:
                self.notifier.notify(alarm)


    def pop_due_alarms(self, now: datetime) -> list[Alarm]:
        """Remove and return alarms due at or before `now`."""

        due_times = [trigger_at for trigger_at in self.alarms if trigger_at <= now]
        due_alarms: list[Alarm] = []

        for trigger_at in due_times:
            due_alarms.extend(self.alarms.pop(trigger_at))

        return sorted(
            due_alarms,
            key=lambda alarm: (alarm.trigger_at, alarm.id),
        )
