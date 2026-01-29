from pathlib import Path
from typing import TextIO


def validate(file: TextIO, col_count: int):
    counter_all = 0
    counter_valid = 0

    while True:
        try:
            # Split Columns
            line = next(file)
            cols_val = line.split(";")
            counter_all += 1
            if len(cols_val) == col_count:
                counter_valid += 1
            else:
                print(f"Invalid Length: {len(cols_val)}")
        except StopIteration:
            break

    print(f"Total: {counter_all:,}")
    print(f"Valid: {counter_valid:,}")
    print(f"Diff : {counter_all - counter_valid:,}")


if __name__ == "__main__":
    import os
    import sys
    _, folder, filename, col_count = sys.argv

    script_dir = os.path.dirname(__file__)
    f = (Path(script_dir) / "final" / folder / filename).with_suffix(".csv").open("r")
    validate(f, int(col_count))
