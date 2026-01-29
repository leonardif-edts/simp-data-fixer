from typing import TextIO
from pathlib import Path

def process_data(f: TextIO, r_f: TextIO, remove_col_idx: str, col_cnt: int, delimiter: str = ";"):
    while True:
        try:
            rows = next(f).split(delimiter)
            cln_rows = [r for i, r in enumerate(rows) if i not in remove_col_idx]
            
            cln_col_cnt = len(cln_rows)
            if cln_col_cnt < col_cnt:
                nrm_rows = cln_rows + ([""] * (col_cnt - cln_col_cnt))
            else:
                nrm_rows = cln_rows
            
            prn_rows = list(map(lambda d: d.strip().replace("\n", ""), nrm_rows))

            out_rows = delimiter.join(prn_rows) + "\n"
            r_f.write(out_rows)
        except StopIteration:
            break
    print("Finish trimming")


# Runtime
if __name__ == "__main__":
    import os
    import sys
    _, folder, filename, remove_col_idx, col_cnt = sys.argv

    script_dir = os.path.dirname(__file__)
    os.makedirs(f"{script_dir}/final/{folder}", exist_ok=True)
    
    f = (Path(script_dir) / "staging" / folder / filename).with_suffix(".csv").open("r")
    r_f = (Path(script_dir) / "final" / folder / filename).with_suffix(".csv").open("w")
    remove_col_idx = list(map(int, remove_col_idx.split(","))) if (remove_col_idx != '-') else []
    process_data(f, r_f, remove_col_idx, int(col_cnt))