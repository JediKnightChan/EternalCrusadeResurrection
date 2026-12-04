import json

with open("./data/forge_lsm_v2.json") as f:
    data = json.load(f)

new_lines = []
for i, line in enumerate( data["lines"]):
    print(f"{line['speaker']}: {line['text']}")
