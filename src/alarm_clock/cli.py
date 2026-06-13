from datetime import datetime
from typing import cast

from alarm_clock.clock import AlarmClock
from alarm_clock.literals import CommandType
from alarm_clock.notifier import Notifier
from alarm_clock.parser import CommandParser
from alarm_clock.utils import format_datetime, print_alarms

HELP_TEXT = """Commands:
  add <HH:MM[:SS]> [-m <message>]   Add using local 24-hour time
  add -r <duration> [-m <message>]  Add a relative alarm (10s, 5m, 1h30m)
  list                              List pending alarms
  cancel <alarm-id>                 Cancel a pending alarm
  help                              Show this help
  quit                              Stop the alarm clock
"""
def run_cli(
    clock: AlarmClock,
    parser: CommandParser,
) -> int:
    clock.start()
    print("Alarm Clock CLI. Type 'help' for commands.")

    try:

        while True:
            try:
                raw = input("alarm-clock> ")

            except EOFError:
                print()
                break

            try:
                now = datetime.now()
                command, args = parser.parse(raw, now)

            except ValueError as exc:
                print(f"Error: {exc}")
                continue

            match command:
                case CommandType.ADD:
                    alarm = clock.add_alarm(
                        trigger_at=cast(datetime, args["trigger_at"]),
                        message=cast(str | None, args.get("message")),
                    )
                    print(
                        f"Added alarm with ID:{alarm.id} for "
                        f"{format_datetime(alarm.trigger_at)}."
                    )

                case CommandType.LIST:
                    print_alarms(clock.list_alarms())

                case CommandType.CANCEL:
                    alarm_id = cast(str, args["alarm_id"])
                    if clock.cancel_alarm(alarm_id):
                        print(f"Cancelled {alarm_id}.")
                    else:
                        print(f"No pending alarm with ID '{alarm_id}'.")

                case CommandType.HELP:
                    print(HELP_TEXT)

                case CommandType.QUIT:
                    break

    except KeyboardInterrupt:
        print("\nStopping alarm clock.")

    finally:
        clock.stop()

    return 0


def main() -> int:
    notifier = Notifier()
    clock = AlarmClock(notifier)
    parser = CommandParser()
    return run_cli(clock, parser)
