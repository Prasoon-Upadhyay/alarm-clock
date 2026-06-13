import sys
from pathlib import Path

from alarm_clock.clock import Alarm
from alarm_clock.utils import format_datetime

SOUND_FILE = Path(__file__).parent.parent / "assets" / "alarm.wav"


class Notifier:
    """Display triggered alarms and optionally play the configured WAV sound."""

    def __init__(self, sound_enabled: bool = True) -> None:
        """Configure whether notifications should include audible playback."""

        self.sound_enabled = sound_enabled


    def notify(self, alarm: Alarm) -> None:
        """Print an alarm and play its sound"""

        timestamp = format_datetime(alarm.trigger_at)
        print(f"\nALARM [{timestamp}] {alarm.message}", flush=True)

        if not self.sound_enabled:
            return

        try:
            self.play_sound()
        except Exception as exc:
            print(f"Warning: could not play alarm sound ({exc}).", file=sys.stderr)


    def play_sound(self) -> None:
        """Play the WAV on Windows, or use the terminal bell elsewhere."""
        if sys.platform != "win32":
            print("\a", end="", flush=True)
            return

        import winsound

        winsound.PlaySound(
            str(SOUND_FILE),
            winsound.SND_FILENAME,
        )
