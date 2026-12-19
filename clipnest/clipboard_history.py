"""Plain Python history rules; this module does not access the clipboard."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ClipboardEntry:
    """One immutable record. Its ID stays stable when the list is filtered."""

    id: int
    text: str
    copied_at: datetime

    @property
    def summary(self) -> str:
        return self.excerpt("")

    def excerpt(self, query: str) -> str:
        """Show the match even when it is far beyond the start of a long clip."""
        start = 0
        needle = query.strip().casefold()
        if needle:
            folded = self.text.casefold()
            position = folded.find(needle)
            if position > 10:
                if len(folded) != len(self.text):
                    # Case folding can expand a character, e.g. ß to ss.
                    offset = 0
                    for index, char in enumerate(self.text):
                        offset += len(char.casefold())
                        if offset > position:
                            position = index
                            break
                start = max(0, position - 8)
        sample = " ".join(self.text[start:start + 200].split())
        if start:
            sample = "…" + sample
        if len(sample) > 80 or len(self.text) > start + 200:
            return sample[:79] + "…"
        return sample


class ClipboardHistory:
    """Newest-first, bounded history that lives only in process memory."""

    def __init__(self, max_items: int = 100) -> None:
        if isinstance(max_items, bool) or not isinstance(max_items, int):
            raise TypeError("max_items must be an integer")
        if max_items < 1:
            raise ValueError("max_items must be at least 1")
        self.max_items = max_items
        self.paused = False
        self._items: list[ClipboardEntry] = []
        self._next_id = 1

    @property
    def items(self) -> tuple[ClipboardEntry, ...]:
        """Return a read-only view of the records, not the internal list."""
        return tuple(self._items)

    def add(
        self, text: str, *, copied_at: datetime | None = None
    ) -> ClipboardEntry | None:
        if not isinstance(text, str):
            raise TypeError("clipboard text must be a string")
        if self.paused or not text.strip():
            return None
        if self._items and self._items[0].text == text:
            return None

        entry = ClipboardEntry(
            self._next_id, text, copied_at or datetime.now().astimezone()
        )
        self._next_id += 1
        self._items.insert(0, entry)
        del self._items[self.max_items :]
        return entry

    def get(self, entry_id: int) -> ClipboardEntry | None:
        return next((entry for entry in self._items if entry.id == entry_id), None)

    def delete(self, entry_id: int) -> bool:
        for index, entry in enumerate(self._items):
            if entry.id == entry_id:
                del self._items[index]
                return True
        return False

    def clear(self) -> None:
        self._items.clear()

    def search(self, query: str) -> list[ClipboardEntry]:
        needle = query.strip().casefold()
        if not needle:
            return self._items.copy()
        return [entry for entry in self._items if needle in entry.text.casefold()]
