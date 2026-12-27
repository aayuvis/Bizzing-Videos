#!/usr/bin/env python3
"""The channel's pictures. Run it to write art.json, then: ../engine/draw.py art.json art/ ; then brand.py puts them together."""
import importlib.util, json, os
H = os.path.dirname(os.path.abspath(__file__)); film = json.load(open(os.path.join(H, "../films/origins-of-the-bee/art.json")))
CELLS = ("A very wide wall of honeycomb cut from layered deep indigo paper, seen exactly straight on, small regular hexagon cells running off all four edges. The whole middle half of the picture is calm: plain dark empty cells, no lights and no objects there. "
 "At mid-height on the far LEFT edge, a tight cluster of three neighbouring cells glows warm honey gold from inside, and each holds one small paper object: %s. "
 "At mid-height on the far RIGHT edge, a matching cluster of three neighbouring cells glows the same way, and each holds one small paper object: %s. "
 "Both clusters sit exactly halfway between the top and the bottom of the picture and are no taller than a quarter of its height. A few other small cells high up and low down glow very faintly. Nothing else.")
L, R = "an open book with blank pages; a gold medal on a coral ribbon with a blank face; a wooden abacus with coral, gold and cream beads", "a small globe on a stand with simple plain cream land shapes, no borders and no lines; a peacock with its tail open in indigo, teal and gold; a neat stack of blank gold coins"
CELL = "One single large regular hexagon honeycomb cell seen exactly straight on, centred, filling most of the picture: a thick ring of layered deep indigo, plum, coral and cream paper around a smooth, plain, glowing honey gold back wall. %s Around it only the edges of neighbouring dark indigo cells. The cell is completely empty: no bee, no insect, no object."
slots = {"banner-a": {"p": CELLS % (L, R), "ar": "16:9", "size": "4K", "ref": ["../films/origins-of-the-bee/art/comb.webp"]},
 "banner-b": {"p": CELLS % (L, R) + " The clusters are larger and closer to the left and right edges, the objects clear and simple enough to read at a small size.", "ar": "16:9", "size": "4K"},
 "wall": {"p": "Redraw this same honeycomb wall with every glowing cell and every object gone. Only dark, empty, evenly sized indigo and plum paper cells from edge to edge, the same size as the dark ones in the reference, regular and unbroken, with a very soft warm honey glow on the paper rims in the middle of the picture, fading to deep indigo at the corners. No lit cells, no objects.", "ar": "16:9", "size": "4K", "ref": ["art/cells.webp"]},
 "cell-a": {"p": CELL % "The glow is brightest in the middle.", "ar": "1:1"}, "cell-b": {"p": CELL % "The glow is even and pale, like light through cream paper.", "ar": "1:1", "ref": ["../films/origins-of-the-bee/art/comb.webp"]}}
json.dump({"style": film["style"], "sprite_style": film["sprite_style"], "slots": slots}, open(os.path.join(H, "art.json"), "w"), indent=1)
