from alarm_clock.cli import run_cli
from alarm_clock.clock import AlarmClock
from alarm_clock.notifier import Notifier
from alarm_clock.parser import CommandParser


def test_cli_add_list_cancel_and_quit(monkeypatch, capsys) -> None:
    commands = iter(
        [
            "add -r 10s -m Test alarm",
            "list",
            "cancel missing",
            "quit",
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    clock = AlarmClock(Notifier(sound_enabled=False))

    result = run_cli(clock, CommandParser())

    output = capsys.readouterr().out
    assert result == 0
    assert "Added" in output
    assert "Pending alarms" in output
    assert "No pending alarm with ID 'missing'" in output
