#!/usr/bin/env python3
"""What a journey on foot needs in the pack (world.OnFoot): the model that carries a word in the world (world.Label: one box
that is hidden, so only its nameplate shows; the fishing plugin's Ring_Label, made here again) and the key that uses what
is near (FragmentRPG_Use on F). Run from the repository's root: python3 tools/foot_assets.py"""
import json
import struct
import zlib
from pathlib import Path

A = Path("assets")
BASE = "Items/FragmentRPG/Foot"


def dump(o, p):
    p = A / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, indent=2) + "\n", encoding="utf-8")


def png(p, side):
    """A square of clear pixels: the hidden box's texture."""
    raw = b"".join(b"\x00" + b"\x00\x00\x00\x00" * side for _ in range(side))

    def part(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    p = A / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 6, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw, 9)) + part(b"IEND", b""))


def zero():
    return {"x": 0.0, "y": 0.0, "z": 0.0}


def node(i, name, kind, children, settings, layout):
    return {"id": str(i), "name": name, "position": zero(), "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
            "shape": {"type": kind, "offset": zero(), "stretch": {"x": 1.0, "y": 1.0, "z": 1.0}, "settings": settings, "textureLayout": layout,
                      "unwrapMode": "custom", "visible": False, "doubleSided": False, "shadingMode": "flat"}, "children": children}


def main():
    side = {"offset": {"x": 0, "y": 0}, "mirror": {"x": False, "y": False}, "angle": 0}
    box = node(2, "Anchor", "box", [], {"isPiece": False, "size": {"x": 1, "y": 1, "z": 1}}, {f: side for f in ("front", "back", "left", "right", "top", "bottom")})
    dump({"nodes": [node(1, "Label", "none", [box], {"isPiece": False}, {})], "format": "character", "lod": "auto"}, f"Common/{BASE}/Label.blockymodel")
    png(f"Common/{BASE}/Label.png", 32)
    still = [{"time": t, "delta": {"x": 0, "y": 0, "z": 0}, "interpolationType": "smooth"} for t in (0, 60)]
    dump({"formatVersion": 1, "duration": 60, "holdLastKeyframe": False, "nodeAnimations": {"Label": {
        "position": still, "orientation": [], "shapeStretch": [], "shapeVisible": [], "shapeUvOffset": []}}}, f"Common/{BASE}/Label_Idle.blockyanim")
    dump({"Model": f"{BASE}/Label.blockymodel", "Texture": f"{BASE}/Label.png", "EyeHeight": 0.05, "MinScale": 1.0, "MaxScale": 1.0,
          "HitBox": {"Min": {"X": -0.05, "Y": 0.0, "Z": -0.05}, "Max": {"X": 0.05, "Y": 0.1, "Z": 0.05}},
          "AnimationSets": {"Idle": {"Animations": [{"Animation": f"{BASE}/Label_Idle.blockyanim"}]}}}, "Server/Models/FragmentRPG/Rpg_Label.json")
    dump({"Name": "fragmentrpg.input.use.name", "Description": "fragmentrpg.input.use.description", "Scancode": "F"}, "Server/InputActions/FragmentRPG_Use.json")
    lang = A / "Server/Languages/en-US/fragmentrpg.lang"
    words = {"input.use.name": "FragmentRPG: use", "input.use.description": "On a journey: uses what is near (a chest, a station of the camp), or strikes first."}
    text = lang.read_text(encoding="utf-8")
    for k, v in words.items():
        if f"{k} =" not in text:
            text = text.rstrip("\n") + f"\n{k} = {v}\n"
    lang.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
