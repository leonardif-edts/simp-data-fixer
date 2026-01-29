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
    cln_col = cln_col.replace(";", "")
    
    if type == "FLOAT64":
        # Normalize
        cln_col = re.sub(r"^([+-]?)\.(\d+)", r"\g<1>0.\g<2>", cln_col)
        cln_col = re.sub(r"^\.$", "0.0", cln_col)

        FLOAT_REGEX = re.compile(r"^[+-]?(\d+\.\d*)|(\.\d+)|(\d+)")
        if not FLOAT_REGEX.match(col):
            cln_col = ""
    
    elif type == "INT64":
        INT_REGEX = re.compile(r"^[+-]?\d+")
        if not INT_REGEX.match(col):
            cln_col = ""

    elif type == "DATE" or type == "DATETIME":
        # Remove non-date
        DATE_REGEX = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01]) (0[0-9]|1[0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]$")
        if not DATE_REGEX.match(col):
            cln_col = ""

    return cln_col

def main(d_f: TextIO, sch_f: TextIO, out_f: TextIO, delimiter: str = ","):
    schema = read_schema(sch_f)

    header = next(d_f) # Header
    new_header = ";".join(header.split(",")).replace("\n", "")
    out_f.write(new_header + "\n")
    
    print("Start cleaning...")
    row_idx = 0
    while True:
        try:
            row = next(d_f)
            columns = row.split(delimiter)
            cln_columns = []
            for col, sch in zip(columns, schema):
                col = clean_col(col, sch["type"])
                cln_columns.append(col)
            
                row = ";".join(cln_columns).replace("\n", "")
            
            out_f.write(row + "\n")
            row_idx += 1
            if (row_idx % 250_000 == 0):
                print(f"Checkpoint Line: {row_idx:,}")
        except StopIteration:
            print("Finish cleaning")
            break


if __name__ == "__main__":
    import os
    import sys
    from pathlib import Path
    
    _, folder, filename = sys.argv

    script_dir = Path(os.path.dirname(__file__))
    os.makedirs(f"{script_dir}/final/{folder}", exist_ok=True)
    
    d_f = (script_dir / "source" / folder / filename).open("r", errors="ignore")
    sch_f = (script_dir / "schemas" / f"{folder}.json").open("r", errors="ignore")
    out_f = (script_dir / "final" / folder / filename).open("w")
    main(d_f, sch_f, out_f)
