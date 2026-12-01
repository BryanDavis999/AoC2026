from pathlib import Path

text = Path("input.txt").read_text().splitlines()
print(text)
