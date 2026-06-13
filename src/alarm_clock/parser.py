import re
import shlex
from datetime import datetime, time, timedelta

from alarm_clock.literals import CommandType, Errors, Flags, Usage

ParsedArguments = dict[str, object]
ParsedCommand = tuple[CommandType, ParsedArguments]

DURATION_PART = re.compile(r"(\d+)([hms])", re.IGNORECASE)


class CommandParser:
    """Parse interactive input without performing application actions."""

    def parse(self, raw: str, now: datetime) -> ParsedCommand:
        """Parse raw CLI input into a command type and validated arguments."""

        try:
            tokens = shlex.split(raw)
        except ValueError as exc:
            raise ValueError(
                Errors.INVALID_COMMAND.format(reason=exc)
            ) from exc

        if not tokens:
            raise ValueError(Errors.EMPTY_COMMAND)

        try:
            command = CommandType(tokens[0].lower())
        except ValueError as exc:
            raise ValueError(
                Errors.UNKNOWN_COMMAND.format(command=tokens[0])
            ) from exc

        if command is CommandType.ADD:
            return self.parse_add(tokens[1:], now)
        if command is CommandType.CANCEL:
            if len(tokens) < 2:
                raise ValueError(Usage.CANCEL)
            return command, {"alarm_id": tokens[1]}

        return command, {}


    def parse_add(self, tokens: list[str], now: datetime) -> ParsedCommand:
        """Parse an add command's time and optional message arguments."""

        if not tokens:
            raise ValueError(Usage.ADD)

        trigger_at, remaining_tokens = self.parse_alarm_time(tokens, now)
        message = self.parse_message(remaining_tokens)

        arguments: ParsedArguments = {"trigger_at": trigger_at}
        if message is not None:
            arguments["message"] = message

        return CommandType.ADD, arguments


    def parse_alarm_time(
        self,
        tokens: list[str],
        now: datetime,
    ) -> tuple[datetime, list[str]]:
        """Resolve relative or default absolute time and return unused tokens."""

        match tokens[0]:
            case Flags.RELATIVE:
                if len(tokens) < 2:
                    raise ValueError(Usage.ADD_RELATIVE)
                return now + self.parse_relative_time(tokens[1]), tokens[2:]
            case absolute_time:
                return self.parse_absolute_time(absolute_time, now), tokens[1:]


    def parse_message(self, tokens: list[str]) -> str | None:
        """Return the message following `-m`, or `None` when the flag is absent."""

        if Flags.MESSAGE not in tokens:
            return None

        message_flag_index = tokens.index(Flags.MESSAGE)
        message = " ".join(tokens[message_flag_index + 1 :]).strip()
        if not message:
            raise ValueError(Errors.MESSAGE_REQUIRED)

        return message


    def parse_relative_time(self, value: str) -> timedelta:
        """Convert an `h`, `m`, and `s` duration expression into a timedelta."""

        position = 0
        total_seconds = 0
        units_seen: set[str] = set()

        for match in DURATION_PART.finditer(value):
            if match.start() != position:
                raise ValueError(Errors.INVALID_DURATION)

            amount = int(match.group(1))
            unit = match.group(2).lower()
            if unit in units_seen:
                raise ValueError(
                    Errors.DUPLICATE_DURATION_UNIT.format(unit=unit)
                )

            units_seen.add(unit)
            total_seconds += amount * {"h": 3600, "m": 60, "s": 1}[unit]
            position = match.end()

        if position != len(value) or not units_seen:
            raise ValueError(Errors.INVALID_DURATION)
        if total_seconds <= 0:
            raise ValueError(Errors.NON_POSITIVE_DURATION)

        return timedelta(seconds=total_seconds)


    def parse_absolute_time(self, value: str, now: datetime) -> datetime:
        """Resolve a 24-hour time to its next occurrence relative to `now`."""
        
        formats = ("%H:%M", "%H:%M:%S")
        parsed_time: time | None = None

        for format_string in formats:
            try:
                parsed_time = datetime.strptime(value, format_string).time()
                break
            except ValueError:
                continue

        if parsed_time is None:
            raise ValueError(Errors.INVALID_ABSOLUTE_TIME)

        trigger_at = datetime.combine(now.date(), parsed_time, tzinfo=now.tzinfo)
        if trigger_at <= now:
            trigger_at += timedelta(days=1)

        return trigger_at
