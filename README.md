# Alarm Clock CLI

An interactive, in-memory alarm clock built with Python 3.11 and the standard
library. It supports multiple alarms, including several alarms at the same
time, while keeping the CLI responsive. The scope intentionally favors clear
engineering decisions and validation over feature count.

## Features

- Add alarms using absolute local time or relative durations.
- List and cancel multiple pending alarms.
- Support multiple alarms at the same timestamp.
- Keep command input responsive while alarms are waiting.
- Play a WAV notification on Windows.

## Run

Run directly from the source directory:

```powershell
cd src
python -m alarm_clock
```

This executes the package through `alarm_clock/__main__.py`.

Alternatively, install it as a CLI command from the project root:

```powershell
python -m pip install -e .
alarm-clock
```

## Commands

```text
add 18:30 -m "Wrap up"
add 07:30
add -r 10s -m "Take a break"
add -r 1h30m -m "Check the oven"
add -r 5m
list
cancel <alarm-id>
help
quit
```

Absolute local time is the default. Relative durations require `-r`. The `-m`
message is optional; without it, the clock generates a label such as
`Task-4821`. An absolute time that has already passed today is scheduled for
tomorrow.

For `cancel`, `list`, `help`, and `quit`, trailing words are ignored. For
example, `cancel abc123 I like bananas` cancels alarm `abc123`.

Trailing words on `add` are also ignored unless `-m` is present. When `-m` is
used, at least one message word must follow it.

## Architecture

![Two-thread alarm clock architecture](Design.png)

- `Alarm` is an immutable alarm record.
- `CommandParser` converts input into a `CommandType` and argument dictionary.
- `AlarmClock` owns `dict[datetime, list[Alarm]]` and schedules alarms.
- `Notifier` provides guaranteed terminal output and best-effort sound.

The scheduler uses a background thread and `threading.Condition`. It sleeps
until the next alarm without polling, and adding or cancelling an alarm wakes
it to recalculate.

There is one scheduler thread for the entire alarm clock, not one thread per
alarm. The main thread remains available for CLI input while the scheduler
waits for and triggers pending alarms.

The next trigger is selected using `min()` over timestamp keys. This is O(n),
while insertion into a timestamp bucket is O(1) on average.

## Validation

```powershell
pytest
python -m compileall src
```

For a manual check, start the CLI and add two short alarms:

```text
add -r 2s -m First
add -r 3s -m Second
```

## Limitations

- Alarms are lost when the process exits.
- The program must remain open for alarms to trigger.
- There is no recurrence, snooze, persistence, database, or OS service.

## AI Usage

I used AI in three stages:

1. **Planning:** refined the ambiguous requirements and drafted the scope,
   architecture, and implementation plan before coding.
2. **Review:** compared design options such as one-shot versus multi-alarm
   behavior, excessive class abstractions. I kept the
   simplest choices appropriate for the expected scale.
3. **Validation:** generated edge-case ideas and initial pytest cases for
   parsing, cancellation, simultaneous alarms, scheduler wake-up, shutdown, and
   notification failures. I reviewed the output and manually tested the CLI and
   WAV playback.
