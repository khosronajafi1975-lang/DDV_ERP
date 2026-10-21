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

        padding = int(sequence.padding or 0)
        number = f"{sequence.prefix}{sequence.current_value:0{padding}d}"
        return f"{number}{sequence.suffix or ''}"


def next_document_number(session: Session, document_type: str) -> str:
    """Functional shortcut for :meth:`DocumentNumberGenerator.next_number`."""
    return DocumentNumberGenerator(session).next_number(document_type)


__all__ = ["DocumentNumberGenerator", "DocumentSequenceError", "next_document_number"]
