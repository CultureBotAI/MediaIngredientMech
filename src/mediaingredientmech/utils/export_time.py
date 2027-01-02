"""UTC timestamp for flat and browser exports, using the aggregate exporter's epoch format."""

import os
from datetime import datetime, timezone

import click


def export_time() -> datetime:
    """Use the source revision's Unix seconds when supplied, or the current UTC time."""
    value = os.environ.get("SOURCE_DATE_EPOCH")
    if value is None:
        return datetime.now(timezone.utc)
    if not value.isascii() or not value.isdecimal() or (len(value) > 1 and value.startswith("0")):
        raise click.BadParameter(
            "expected non-negative ASCII Unix seconds", param_hint="SOURCE_DATE_EPOCH"
        )
    try:
        return datetime.fromtimestamp(int(value), tz=timezone.utc)
    except (OverflowError, OSError, ValueError) as error:
        raise click.BadParameter(
            "outside the supported UTC calendar range", param_hint="SOURCE_DATE_EPOCH"
        ) from error
