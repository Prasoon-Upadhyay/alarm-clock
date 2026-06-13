from enum import StrEnum


class CommandType(StrEnum):
    """Commands accepted by the interactive CLI."""

    ADD = "add"
    LIST = "list"
    CANCEL = "cancel"
    HELP = "help"
    QUIT = "quit"


class Flags(StrEnum):
    """Optional flags accepted by the add command."""

    RELATIVE = "-r"
    MESSAGE = "-m"


class Usage(StrEnum):
    """Reusable command usage messages."""

    ADD = (
        "Usage: add <HH:MM[:SS]> [-m <message>] "
        "or add -r <duration> [-m <message>]"
    )
    ADD_RELATIVE = "Usage: add -r <duration> [-m <message>]"
    CANCEL = "Usage: cancel <alarm-id>"


class Errors(StrEnum):
    """Reusable validation error templates."""

    INVALID_COMMAND = "Invalid command: {reason}"
    EMPTY_COMMAND = "Enter a command. Type 'help' to see available commands."
    UNKNOWN_COMMAND = (
        "Unknown command '{command}'. Type 'help' to see available commands."
    )
    MESSAGE_REQUIRED = "A message must be provided when using the -m flag."
    INVALID_DURATION = "Duration must look like 10s, 5m, or 1h30m."
    DUPLICATE_DURATION_UNIT = "Duration unit '{unit}' may only appear once."
    NON_POSITIVE_DURATION = "Duration must be greater than zero."
    INVALID_ABSOLUTE_TIME = (
        "Time must use 24-hour format HH:MM or HH:MM:SS."
    )
    ALARM_NOT_IN_FUTURE = "Alarm time must be in the future."
