from .file_type import ExtractedFile
import re

_ROWS_PER_BATCH = 50  # rows per chunk; keeps each batch within embedding token limits


def _compact_markdown(md: str) -> str:
    # remove spaces right after | and right before |
    lines = md.split(chr(10))
    new_lines = []
    for line in lines:
        line = re.sub(r"\|\s+", "|", line)
        line = re.sub(r"\s+\|", "|", line)
        new_lines.append(line)

    return chr(10).join(new_lines)


def parse_csv(file: ExtractedFile) -> list[str]:
    import pandas as pd
    import csv

    raw_bytes = file.file.getvalue()

    try:
        sample = raw_bytes[:8192].decode("utf-8")
    except UnicodeDecodeError:
        sample = raw_bytes[:8192].decode("latin-1", errors="replace")

    try:
        dialect = csv.Sniffer().sniff(sample)
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","

    try:
        raw_bytes.decode("utf-8")
        encoding = "utf-8"
    except UnicodeDecodeError:
        encoding = "latin-1"

    import io
    df = pd.read_csv(io.BytesIO(raw_bytes), sep=delimiter, encoding=encoding, on_bad_lines="skip")
    df = df.dropna(axis=1, how="all")
    df.fillna("", inplace=True)

    tables = []
    for i in range(0, len(df), _ROWS_PER_BATCH):
        batch = df.iloc[i : i + _ROWS_PER_BATCH]
        md = batch.to_markdown(index=False, tablefmt="github")
        tables.append(_compact_markdown(md))

    return tables
