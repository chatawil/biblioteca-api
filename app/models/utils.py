from datetime import UTC, datetime


def utcnow() -> datetime:
    """Data/hora atual em UTC (com timezone), sem microssegundos."""
    return datetime.now(UTC).replace(microsecond=0)
