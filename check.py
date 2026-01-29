from typing import TextIO
from pathlib import Path
from datetime import datetime

def check_header(src_file: TextIO, out_file: TextIO, s_idx: int, e_idx: int):
    # Clear output
    out_file.write(f"-- Check {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} --\n\n")

    # Read file
    for _ in range(s_idx - 1):
        next(src_file)

    cnt = e_idx - s_idx + 1
    for i in range(cnt):
        line = next(src_file)
        
        # Write logs
        out_file.write(f"Line {i+s_idx:06}: {line.rstrip()}\n")


if __name__ == "__main__":
    import os
    import sys
    _, group, folder, filename, s_idx, e_idx = sys.argv
    
    script_dir = os.path.dirname(__file__)
    src_file = (Path(script_dir) / group / folder / filename).open("r")
    out_file = (Path(script_dir) / "check.txt").open("w")
    
    check_header(src_file, out_file, int(s_idx), int(e_idx))