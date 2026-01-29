import os
from typing import List, TextIO

from pathlib import Path
data = Path("fo_emplo/FO_EMPLO_3500.txt")

##### REMOVE #####
def remove_header(f: TextIO, n: int):
    for _ in range(n):
        next(f)

ALLOWED_BYTES = {9, 10, 13}
def remove_null_nonprintable(b_line: bytes) -> bytes:
    b_out = b_line.replace(b"\x00", b"")
    b_out = bytes(
        b for b in b_out
        if b >= 32 or b in ALLOWED_BYTES
    )
    return b_out


##### WRITER #####
def write_line(r_f: TextIO, line: List[str], header_cnt: int):
    delimiter_cnt = header_cnt - 1
    line_join = ";".join(map(lambda d: d.replace(";", ""), line))

    line_delimiter = line_join.count(";")
    if line_delimiter < delimiter_cnt:
        line_join += (";" * (delimiter_cnt - line_delimiter) )
    r_f.write(line_join.strip() + "\n")


##### PROCESS #####
def process_data(f: TextIO, r_f: TextIO, header_cnt: int, skip_header: int):
    remove_header(f, skip_header)
    
    while True:
        try:
            b_line = next(f)
            b_out = remove_null_nonprintable(b_line)

            line = b_out.decode("utf-8", errors="ignore").strip()

            # Remove empty line
            if len(line) == 0:
                continue

            # Remove unwanted characters
            line = line.replace('"', '')
            
            # Validate Columns Must be N
            line_vals = line.split("\t")
            line_cols = len(line_vals)
            if line_cols <= header_cnt:
                # Remove newline
                line_vals = list(map(lambda c: c.replace("\n", "").replace("\r", ""), line_vals))
                write_line(r_f, line_vals, header_cnt)
            
        except StopIteration:
            break
    print("Finish cleaning")


# Runtime
if __name__ == "__main__":
    import sys
    _, folder, filename, header_cnt, skip_header = sys.argv

    script_dir = os.path.dirname(__file__)
    os.makedirs(f"{script_dir}/staging/{folder}", exist_ok=True)
    f = (Path(script_dir) / "source" / folder / filename).with_suffix(".txt").open("rb")
    r_f = (Path(script_dir) / "staging" / folder / filename).with_suffix(".csv").open("w")
    process_data(f, r_f, int(header_cnt), int(skip_header))
