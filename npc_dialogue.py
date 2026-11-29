from pathlib import Path
import tomllib


with (Path(__file__).resolve().parent/'docs'/'NPC_대사.toml').open('rb') as source:
    CAST = tomllib.load(source)


def speak(key, turns):
    lines = CAST[key]['talk']
    index = turns.get(key, 0) % len(lines)
    turns[key] = (index + 1) % len(lines)
    return lines[index]


def speaker(key):
    record = CAST[key]
    return f"{record['name']} · {record['role']}"
