import json

with open("./data/forge_lsm_v2.json") as f:
    data = json.load(f)

new_lines = []
for i, line in enumerate( data["lines"]):
    line["i"] = i
    new_lines.append(line)
data["lines"] = new_lines
print(data)
with open("./data/forge_lsm_v2.json", "w") as f:
    json.dump(data, f, indent=4)