"""Read large TSV fields without changing the CSV limit for other readers."""

import csv
import importlib.util
from collections.abc import Iterable


class _Rows:
    """Adapt the private parser's exception to the public csv.Error interface."""

    def __init__(self, parser, lines):
        self.reader = parser.reader(lines, delimiter="\t")
        self.error = parser.Error

    def __iter__(self):
        return self

    def __next__(self):
        try:
            return next(self.reader)
        except self.error as exc:
            raise csv.Error(str(exc)) from exc

    @property
    def line_num(self):
        return self.reader.line_num

    @property
    def dialect(self):
        return self.reader.dialect


def wide_tsv_reader(lines: Iterable[str], field_limit: int) -> csv.DictReader:
    # CPython's _csv stores its field limit on the module instance. A private
    # instance lets this reader accept large fields even during concurrent reads.
    spec = importlib.util.find_spec("_csv")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot initialize a private TSV reader")
    parser = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    if parser.field_size_limit is csv.field_size_limit:
        raise RuntimeError("Wide TSV reader shares the process CSV limit")
    parser.field_size_limit(field_limit)
    result = csv.DictReader((), delimiter="\t")
    # DictReader consumes the iterator, line_num and dialect. Typeshed declares
    # only the concrete C Reader here, which cannot be subclassed.
    result.reader = _Rows(parser, lines)  # type: ignore[assignment]
    return result
