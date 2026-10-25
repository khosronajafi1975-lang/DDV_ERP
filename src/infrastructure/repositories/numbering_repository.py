"""Transactional document-number allocation.

The numbering *structure* is declared in
:mod:`src.masterdata.numbering.sequences`; this module owns the allocation
logic: it locks the sequence row, increments the counter and formats the
resulting document number.

The lock is a row level ``SELECT ... FOR UPDATE``, so two concurrent
transactions can never receive the same number.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.masterdata.numbering.sequences import DocumentSequence

#: Separators that belong *between* the prefix and the counter.
SEPARATORS = ("-", "_", "/", " ")


def format_document_number(prefix: str, counter: int, padding: int, suffix: str) -> str:
    """Render a document number out of its sequence definition.

    The separator between the prefix and the counter may be stored either in
    the prefix (``"INQ-"``) or as a pure separator suffix (``"-"``); both
    definitions render the canonical ``INQ-000001`` form.
    """
    prefix = prefix or ""
    suffix = suffix or ""
    number = f"{counter:0{padding}d}"
    if suffix in SEPARATORS and prefix and not prefix.endswith(SEPARATORS):
        return f"{prefix}{suffix}{number}"
    return f"{prefix}{number}{suffix}"


class DocumentSequenceError(RuntimeError):
    """Raised when a document sequence is missing, inactive or unusable."""


class DocumentNumberGenerator:
    """Allocates unique document numbers from ``masterdata.md_document_sequences``."""

    def __init__(self, session: Session) -> None:
        """Bind the generator to an open session (and therefore a transaction)."""
        self.session = session

    def next_number(self, document_type: str) -> str:
        """Return the next formatted number for ``document_type``.

        The counter increment happens inside the caller's transaction, so a
        rolled back insert also rolls back the consumed number.
        """
        stmt = select(DocumentSequence).where(DocumentSequence.document_type == document_type).with_for_update()
        sequence = self.session.scalars(stmt).first()
        if sequence is None:
            raise DocumentSequenceError(f"توالی شماره‌گذاری «{document_type}» تعریف نشده است.")
        if not sequence.is_active:
            raise DocumentSequenceError(f"توالی شماره‌گذاری «{document_type}» غیرفعال است.")

        sequence.current_value = int(sequence.current_value or 0) + 1
        self.session.flush()

        return format_document_number(
            sequence.prefix,
            sequence.current_value,
            int(sequence.padding or 0),
            sequence.suffix or "",
        )


def next_document_number(session: Session, document_type: str) -> str:
    """Functional shortcut for :meth:`DocumentNumberGenerator.next_number`."""
    return DocumentNumberGenerator(session).next_number(document_type)


__all__ = [
    "SEPARATORS",
    "DocumentNumberGenerator",
    "DocumentSequenceError",
    "format_document_number",
    "next_document_number",
]
