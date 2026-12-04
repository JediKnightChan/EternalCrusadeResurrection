import json

with open("../AiVoicover/data/forge_csm.json", "r") as f:
    data = json.load(f)

new_lines = []
for i, el in enumerate(data["lines"]):
    el["i"] = i
    new_lines.append(el)

data["lines"] = new_lines

with open("../AiVoicover/data/forge_csm.json", "w") as f:
    json.dump(data, f, indent=4)
