import csv
from pathlib import Path

p = Path(r"backend\data\corpus\metadata\bm25_20_query_benchmark_20261206.csv")

print("FILE:", p)
print("EXISTS:", p.exists())
print("\nRAW BYTES:")
data = p.read_bytes()
print(data[:1000])

print("\nUTF-8 DECODE:")
try:
    decoded = data.decode("utf-8")
    print("UTF-8 decoding: SUCCESS")
except UnicodeDecodeError as e:
    print("UTF-8 decoding: FAILED", e)
    decoded = data.decode("utf-8", errors="replace")

print("\nQUESTION MARK COUNT:", decoded.count("?"))

print("\nURDU QUERY ROWS:")
with p.open("r", encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        if row["query_id"].startswith(("U", "C")):
            print(
                row["query_id"],
                repr(row["query"]),
                [hex(ord(ch)) for ch in row["query"][:15]]
            )
