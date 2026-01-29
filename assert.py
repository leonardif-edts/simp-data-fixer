import re
import json
from typing import Dict, List, TextIO


def read_schema(sch_f: TextIO) -> List[Dict[str, str]]:
    schema = json.loads(sch_f.read())
    return schema

def clean_col(col: str, type: str):
    if (col == "") or (col.upper() in ("N/A", "NA", "NULL")):
        return ""

    cln_col = re.sub(r"(^\s+)|(\s+$)", "", col)
    cln_col = re.sub(r"(^\s+)$", r"\g<1>", cln_col)
    
    if type == "FLOAT64":
        # Normalize
        cln_col = re.sub(r"^([+-]?)\.(\d+)", r"\g<1>0.\g<2>", cln_col)
        cln_col = re.sub(r"^\.$", "0.0", cln_col)
    elif type == "DATE":
        # Remove non-date
        DATE_REGEX = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01]) (0[0-9]|1[0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]$")
        if not DATE_REGEX.match(col):
            cln_col = ""
    return cln_col


def assert_row(schema: List[Dict[str, str]], row: str, delimiter: str = ","):
    columns = row.split(delimiter)

    try:
        for col, sch in zip(columns, schema):
            col = clean_col(col, sch["type"]) # TEMP
            if (col.strip()) == "" or (col is None):
                continue
            if sch["type"] == "DATE":
                assert isinstance(col, str), "value not STRING"
            
                DATE_REGEX = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01]) (0[0-9]|1[0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]$")
                assert DATE_REGEX.match(col), f"invalid DATE format: {col}"
                
            elif sch["type"] == "FLOAT64":
                assert isinstance(col, str), "value not STRING"
                
                FLOAT_REGEX = re.compile(r"^[+-]?(\d+\.\d*)|(\.\d+)|(\d+)")
                assert FLOAT_REGEX.match(col), f"invalid FLOAT format: {col}"
            
            elif sch["type"] == "INT64":
                assert isinstance(col, str), "value not STRING"
                
                INT_REGEX = re.compile(r"^[+-]?\d+")
                assert INT_REGEX.match(col), f"invalid INT format: {col}"

    except AssertionError as exc:
        raise AssertionError(f"Column {sch['name']}: {str(exc)}")


def main(d_f: TextIO, sch_f: TextIO):
    schema = read_schema(sch_f)

    _ = next(d_f)
    row_idx = 0
    while True:
        try:
            row = next(d_f)
            try:
                assert_row(schema, row)
            except AssertionError as err:
                print(f"Issue at row {row_idx:,}: {str(err)}")
                break
            
            row_idx += 1
            if (row_idx % 500_000 == 0):
                print(f"Checkpoint line: {row_idx:,}")
        except StopIteration:
            print("Finish Assertions")
            break


if __name__ == "__main__":
    import os
    import sys
    from pathlib import Path
    
    _, group, folder, filename = sys.argv

    script_dir = Path(os.path.dirname(__file__))
    d_f = (script_dir / group / folder / filename).open("r")
    sch_f = (script_dir / "schemas" / f"{folder}.json").open("r")
    main(d_f, sch_f)
