"""List a GLB's animations and, for each, the first rotation key of the top joints, to find a clip that tips the body.
python -I glb_anims.py FILE.glb [NAME_FILTER]
"""
import json, struct, sys

b = open(sys.argv[1], "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl])
bin0 = 20 + jl + 8
flt = sys.argv[2] if len(sys.argv) > 2 else ""
nodes = j["nodes"]
parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
skin = j["skins"][0]
joints = skin["joints"]
roots = [n for n in joints if parent.get(n) not in joints]
print("skin root joints:", [(n, nodes[n].get("name"), nodes[n].get("rotation")) for n in roots][:4])
print("scene roots:", [(n, nodes[n].get("name"), nodes[n].get("rotation")) for n in j["scenes"][0]["nodes"]])


def first(acc_i, n=4):
    a = j["accessors"][acc_i]
    v = j["bufferViews"][a["bufferView"]]
    off = bin0 + v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return [round(x, 3) for x in struct.unpack_from("<" + "f" * n, b, off)], a["count"]


for an in j["animations"]:
    if flt and flt not in an["name"]:
        continue
    rot = [(c["target"]["node"], an["samplers"][c["sampler"]]) for c in an["channels"] if c["target"]["path"] == "rotation"]
    top = [(n, first(s["output"])) for n, s in rot if n in roots or parent.get(n) in roots][:3]
    print(an["name"], "| channels", len(an["channels"]), "| top rotations", top)
