"""Clock class file."""

import time
from abc import ABC, abstractmethod


class Clock(ABC):
    """Clock class."""

    @abstractmethod
    def now(self) -> int:
        """Time in this moment."""
        pass


class SystemClock(Clock):
    """System time class."""

    def now(self) -> int:
        """System time in this moment."""
        return int(time.time())
