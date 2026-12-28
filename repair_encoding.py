from pathlib import Path

path = Path("frontend/src/App.tsx")
backup = path.with_suffix(".tsx.encoding-backup")

content = path.read_text(encoding="utf-8")
backup.write_text(content, encoding="utf-8")

special = {
    "Ÿ": 0x9F,
    "Ž": 0x8E,
    "™": 0x99,
    "œ": 0x9C,
    "ž": 0x9E,
    "ƒ": 0x83,
    "€": 0x80,
    "–": 0x96,
    "—": 0x97,
    "‘": 0x91,
    "’": 0x92,
    "“": 0x93,
    "”": 0x94,
    "…": 0x85,
    "\u008f": 0x8F,
}

def repair(value):
    raw = bytearray()
    for char in value:
        if ord(char) < 256:
            raw.append(ord(char))
        elif char in special:
            raw.append(special[char])
        else:
            return value

    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return value

# Repair repeated encoding damage, if present.
for _ in range(2):
    repaired = repair(content)
    if repaired == content:
        break
    content = repaired

path.write_text(content, encoding="utf-8")
print("Encoding repair completed.")
print(f"Original backup: {backup}")
