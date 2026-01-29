
import sys
_, raw_row = sys.argv

row = raw_row.split("\t")
print(f"Length    : {len(row)}")
empty_cols = []
for i, c in enumerate(row):
    if c == "":
        empty_cols.append(str(i))
print(f"Empty Cols: {','.join(empty_cols)}")
