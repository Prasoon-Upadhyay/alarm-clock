from datetime import datetime

from alarm_clock.clock import Alarm


def format_datetime(value: datetime) -> str:
    """Format a datetime consistently for CLI output."""
    return value.strftime("%Y-%m-%d %H:%M:%S")


def print_alarms(alarms: list[Alarm]) -> None:
    """Print pending alarms in the order provided."""
    if not alarms:
        print("No pending alarms.")
        return

    print("Pending alarms:")
    for alarm in alarms:
        print(f"  {alarm.id}  {format_datetime(alarm.trigger_at)}  {alarm.message}")
