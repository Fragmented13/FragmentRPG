#!/usr/bin/env python3
"""
What the people of the base do with their hands (Dec 25, 2026): motions of our own for the player's body, written as the road's people's are (folk_clips.py: turns in degrees
from the rest pose, the body faces +z, its left is +x, an arm at x -90 points ahead). Two kinds: what somebody works or passes the time at (they go round), and what they do in
the silent scenes when he comes home. tools/base_assets.py writes them into the pack as the item animation set Rpg_Base; design/render/base7_hands.py makes what they hold.

'top' beside a clip: the legs are left alone, so that one can walk with it.
"""
from clips_rpg import on
from folk_clips import CLAP, CLAP_IN, CROSS, FLAT, GIVE, HAMMER_ON, HAMMER_UP, LAID, SEAT, SEAT2, STAND, UP, WAVE_UP, Body, arms, body, legs

TOP = ('Belly', 'Chest', 'Head', 'L-Arm', 'L-Forearm', 'L-Hand', 'R-Arm', 'R-Forearm', 'R-Hand')


def top(ms, keys, loop=True, blend=0.25):
    """The back, the head and both arms; the legs go on walking."""
    return Body(ms, [(k[0], {n: v for n, v in k[1].items() if n in TOP}) + tuple(k[2:]) for k in keys], loop, blend)


# ---------------------------------------------------------------- at work
# a book open in the right hand before the chest, the left goes to the page and turns it
READ = on(STAND, body((0, 0, 0), (0, 0, 0), (2, 0, 0), (6, -4, 0), (24, -6, 0)), arms('R', -34, 26, 2, 74, UP), arms('L', -34, 22, 4, 82, (0, 0, 0)))
READ2 = on(READ, body((0, -.6, 0), (0, 0, 0), (3, 0, 0), (7, -4, 0), (25, 4, 0)))
PAGE = on(READ, body((0, 0, 0), (0, 0, 0), (2, 0, 0), (6, 2, 0), (22, 6, 0)), arms('L', -52, 6, 6, 76, (-16, 0, 0)))
PAGE_ON = on(READ, body((0, 0, 0), (0, 0, 0), (2, 0, 0), (6, -6, 0), (24, -10, 0)), arms('L', -46, 44, 2, 74, (10, 0, 0)))
# a ladle through a pot at his belt: round and round, then a taste
POT = on(STAND, body((0, -2, 0), (0, 0, 0), (12, 0, 0), (12, 6, 0), (6, -4, 0)), arms('R', -56, 8, 6, 34, UP), arms('L', -14, 26, 14, 74), legs('R', 2, 8, 7), legs('L', -8, 12, 7))
TASTE = on(POT, body((0, 0, 0), (0, 0, 0), (2, 0, 0), (2, 8, 0), (-4, -8, 6)), arms('R', -64, 26, 6, 104, (UP, (-50, 0, 0))))


def round_(k, base=POT, x=-56, y=8):
    return on(base, arms('R', x + (5 if k in (0, 3) else -6), y + (8 if k in (0, 1) else -9), 6, 34 + (4 if k in (0, 3) else -8), UP))


# a flask held up against the light, shaken, looked at, poured
FLASK = on(STAND, body((0, 0, 0), (0, 0, 0), (-1, -4, 0), (-3, -8, 0), (-14, -10, 0)), arms('R', -112, 10, 8, 38, UP), arms('L', -30, 24, 6, 86))
SHAKE = on(FLASK, arms('R', -106, 4, 10, 48, UP))
POUR = on(STAND, body((0, -1, 1), (0, 0, 0), (8, -6, 0), (10, -8, 0), (14, 4, 0)), arms('R', -62, 12, 14, 58, (0, 0, 66)), arms('L', -40, 18, 4, 60))
# both hands on the wheel
WHEEL = on(STAND, body((0, -2, 0), (0, 0, 0), (4, 0, 0), (4, 0, 0), (-6, 0, 0)), arms('R', -82, 4, 14, 34, (-30, 0, 0)), arms('L', -82, 4, 14, 34, (-30, 0, 0)), legs('R', 6, 6, 9), legs('L', -8, 10, 9))
PORT = on(WHEEL, body((0, -3, 0), (0, 0, 0), (4, 0, 5), (4, 8, 6), (-4, 14, 0)), arms('R', -108, 8, 12, 26, (-30, 0, 0)), arms('L', -54, 6, 16, 44, (-30, 0, 0)))
STARBOARD = on(WHEEL, body((0, -3, 0), (0, 0, 0), (4, 0, -5), (4, -8, -6), (-4, -14, 0)), arms('L', -108, 8, 12, 26, (-30, 0, 0)), arms('R', -54, 6, 16, 44, (-30, 0, 0)))
# a hand over the eyes, then an arm out to where it is
SPY = on(STAND, body((0, 0, 1), (0, 0, 0), (4, 0, 0), (4, 8, 0), (-6, 0, 0)), arms('L', -124, 6, 30, 98, (0, 0, 0)), arms('R', 6, 0, 10, 22))
THERE = on(STAND, body((0, 0, 2), (0, 0, 0), (4, 6, 0), (4, 14, 0), (-6, 4, 0)), arms('R', -96, -10, 4, 6, (0, 0, 0)), arms('L', -18, 26, 16, 88), legs('L', -14, 12, 5))
# over a table: one hand on it, the other along a line of the map
CHART = on(STAND, body((0, -3, 1), (0, 0, 0), (18, 0, 0), (16, 4, 0), (6, -4, 0)), arms('L', -44, 2, 10, 12, (-34, 0, 0)), arms('R', -50, 4, 6, 24, (-20, 0, 0)), legs('R', 6, 6, 7), legs('L', -8, 10, 7))
CHART_ON = on(CHART, body((0, -3, 1), (0, 0, 0), (19, 0, 0), (17, -8, 0), (6, 8, 0)), arms('R', -54, 34, 4, 18, (-20, 0, 0)))
THINK = on(CHART, body((0, -1, 0), (0, 0, 0), (8, 0, 0), (6, 2, 0), (4, 10, 4)), arms('R', -56, 34, 0, 112, (0, 0, 0)))
# a blade along a stone: short, quick strokes
WHET = on(STAND, body((0, -2, 0), (0, 0, 0), (14, 0, 0), (14, 6, 0), (12, -6, 0)), arms('L', -44, 14, 6, 66, (0, 0, 0)), arms('R', -46, 24, 2, 72, (10, 0, 0)), legs('R', 2, 8, 7), legs('L', -8, 12, 7))
WHET_ON = on(WHET, body((0, -2, 0), (0, 0, 0), (15, 0, 0), (15, -4, 0), (12, -4, 0)), arms('R', -62, 4, 6, 30, (14, 0, 0)))
# somebody shows how a blow goes: guard, back, through, and stands again
GUARD = on(STAND, body((0, -3, 0), (0, 0, 0), (6, 0, 0), (6, 14, 0), (-6, -12, 0)), arms('R', -44, 10, 14, 70, (UP, (18, 0, 0))), arms('L', -60, 22, 8, 84), legs('R', 14, 16, 8), legs('L', -26, 22, 6))
BACK = on(GUARD, body((0, -4, -2), (0, 0, 0), (0, 10, 0), (-4, 28, 0), (0, -30, 0)), arms('R', -128, -20, 34, 72, (0, 0, 0)))
THROUGH = on(GUARD, body((0, -7, 5), (0, 0, 0), (14, -12, 0), (16, -30, 0), (-12, 30, 0)), arms('R', -48, 34, 6, 10, (30, 0, 0)), arms('L', 10, 0, 30, 40), legs('R', 26, 20, 8), legs('L', -44, 44, 6))
# both hands on a skin, one after the other
BEAT = on(STAND, body((0, -3, 1), (0, 0, 0), (14, 0, 0), (12, 0, 0), (4, 0, 0)), arms('R', -56, 10, 8, 62, (10, 0, 0)), arms('L', -56, 10, 8, 62, (10, 0, 0)), legs('R', 0, 10, 8), legs('L', -6, 12, 8))
BEAT_R = on(BEAT, body((0, -3.6, 1), (0, 0, 0), (15, 0, 0), (13, -5, 0), (8, 4, 0)), arms('R', -40, 12, 8, 34, (18, 0, 0)), arms('L', -72, 10, 10, 78, (0, 0, 0)))
BEAT_L = on(BEAT, body((0, -3.6, 1), (0, 0, 0), (15, 0, 0), (13, 5, 0), (8, -4, 0)), arms('L', -40, 12, 8, 34, (18, 0, 0)), arms('R', -72, 10, 10, 78, (0, 0, 0)))

# ---------------------------------------------------------------- passing the time
EAT = on(SEAT, body((0, -15, -2), (-4, 0, 0), (12, 0, 0), (12, 0, 0), (2, 0, 0)), arms('R', -50, 14, 6, 40, (0, 0, 0)), arms('L', -42, 14, 8, 50, (0, 0, 0)))
BITE = on(EAT, body((0, -15, -2), (-4, 0, 0), (10, 0, 0), (10, 2, 0), (8, 0, 0)), arms('R', -66, 30, 4, 112, (0, 0, 0)))
CHEW = on(EAT, body((0, -15, -2), (-4, 0, 0), (9, 0, 0), (8, -6, 0), (-8, 8, 0)))
# a rod out over the water, the line down from its tip; now and then a pull
ROD = on(STAND, body((0, -1, 0), (0, 0, 0), (4, 0, 0), (4, 6, 0), (8, -4, 0)), arms('R', -44, 10, 8, 42, (UP, (46, 0, 0))), arms('L', -40, 24, 4, 58), legs('R', 6, 4, 8), legs('L', -10, 8, 8))
ROD2 = on(ROD, body((0, -1.6, 0), (0, 0, 0), (5, 0, 0), (5, 6, 0), (10, -2, 0)))
PULL = on(ROD, body((0, -4, -3), (0, 0, 0), (-6, 0, 0), (-8, 8, 0), (2, -6, 0)), arms('R', -76, 10, 8, 66, (UP, (8, 0, 0))), arms('L', -66, 24, 4, 76), legs('R', -4, 18, 8), legs('L', -18, 22, 8))
# the arms on a wall a block high, a foot behind the other, and all of it to look at
WALL = on(STAND, body((0, 1, -9), (16, 0, 0), (18, 0, 0), (16, 0, 0), (-30, 0, 0)), arms('R', -66, 24, 6, 70, (0, 0, 0)), arms('L', -66, 24, 6, 70, (0, 0, 0)), legs('R', -4, 4, 4, (FLAT, (0, 0, 0))), legs('L', -20, 30, 5, (FLAT, (30, 0, 0))))
WALL2 = on(WALL, body((0, .4, -9), (16, 0, 0), (19, 0, 0), (17, 10, 0), (-28, 26, 0)))
WALL3 = on(WALL, body((0, .4, -9), (16, 0, 0), (19, 0, 0), (17, -10, 0), (-28, -24, 0)))
# on the back in the grass, the hands under the head, one foot over the other
DOZE = on(LAID, body((0, -29, 0), (-88, 0, 0), (0, 0, 0), (0, 0, 0), (8, 0, 4)), arms('R', -164, 0, 34, 128, (0, 0, 0)), arms('L', -164, 0, 34, 128, (0, 0, 0)), legs('R', 0, 0, 2, (0, -8, 0)), legs('L', -8, 4, -8, (0, 10, 0)))
DOZE2 = on(DOZE, body((0, -28.2, 0), (-88, 0, 0), (-2, 0, 0), (-3, 0, 0), (9, 0, 4)))

# ---------------------------------------------------------------- in the silent scenes
UPPED = on(STAND, body((0, 3, 0), (0, 0, 0), (-8, 0, 0), (-12, 0, 0), (-22, 0, 0)), arms('R', -170, 0, 16, 10), arms('L', -170, 0, 16, 10))
UNDER = on(STAND, body((0, -12, 0), (0, 0, 0), (10, 0, 0), (8, 0, 0), (-24, 0, 0)), arms('R', -78, 0, 12, 64, (-30, 0, 0)), arms('L', -78, 0, 12, 64, (-30, 0, 0)), legs('R', -34, 58, 10), legs('L', -34, 58, 10))
# lying in the air, everything flung out
AIR = on(LAID, body((0, 0, 0), (-84, 0, 0), (-10, 0, 0), (-10, 0, 0), (-8, 0, 0)), arms('R', -30, 0, 86, 10), arms('L', -30, 0, 86, 10), legs('R', -30, 26, 26, (0, 0, 0)), legs('L', 6, 20, 26, (0, 0, 0)))
AIR2 = on(AIR, arms('R', 20, 0, 110, 20), arms('L', 20, 0, 70, 20), legs('R', 6, 20, 26, (0, 0, 0)), legs('L', -30, 26, 26, (0, 0, 0)))
# somebody on the shoulders, the hands on their shins; and who sits there
BEARS = on(STAND, body((0, 0, 0), (0, 0, 0), (2, 0, 0), (0, 0, 0), (6, 0, 0)), arms('R', -126, 14, 8, 116, (0, 0, 0)), arms('L', -126, 14, 8, 116, (0, 0, 0)))
RIDES = on(SEAT, body((0, -15, 0), (6, 0, 0), (0, 0, 0), (0, 0, 0), (-6, 0, 0)), arms('R', -150, 0, 24, 20), arms('L', -150, 0, 24, 20), legs('R', -82, 88, 8, (0, 0, 0)), legs('L', -82, 88, 8, (0, 0, 0)))
RIDES2 = on(RIDES, body((0, -14, 0), (6, 0, 4), (0, 0, 4), (0, 0, 4), (-6, 0, 6)), arms('R', -166, 0, 40, 10), arms('L', -138, 0, 14, 40))
# a bow, an arm across the belly
BOW = on(STAND, body((0, -3, -4), (14, 0, 0), (26, 0, 0), (24, 0, 0), (10, 0, 0)), arms('R', -34, 48, 0, 92, (0, 0, 0)), arms('L', 26, 0, 26, 10), legs('R', -16, 4, 3), legs('L', -10, 14, 3))
# round a ring, hand in hand: arms out, a hop from one foot to the other
RING_L = on(STAND, body((0, 3, 0), (0, 0, 6), (0, 0, 0), (-4, 0, -4), (-10, 0, 6)), arms('R', -14, 0, 74, 14), arms('L', -14, 0, 74, 14), legs('R', -34, 40, 10), legs('L', 0, 2, 6))
RING_R = on(STAND, body((0, 3, 0), (0, 0, -6), (0, 0, 0), (-4, 0, 4), (-10, 0, -6)), arms('R', -14, 0, 74, 14), arms('L', -14, 0, 74, 14), legs('L', -34, 40, 10), legs('R', 0, 2, 6))
RING_M = on(STAND, body((0, -3, 0), (0, 0, 0), (2, 0, 0), (0, 0, 0), (-6, 0, 0)), arms('R', -14, 0, 68, 14), arms('L', -14, 0, 68, 14), legs('L', -10, 16, 8), legs('R', -10, 16, 8))
# how large it was
WIDE = on(STAND, body((0, 0, 0), (0, 0, 0), (-4, 0, 0), (-8, 0, 0), (-10, 0, 0)), arms('R', -62, -4, 62, 14, (0, 0, 0)), arms('L', -62, -4, 62, 14, (0, 0, 0)))
WIDER = on(WIDE, body((0, 1, 0), (0, 0, 0), (-6, 0, 0), (-12, 0, 0), (-10, 0, 6)), arms('R', -50, -4, 88, 6), arms('L', -50, -4, 88, 6))
SO = on(STAND, body((0, 0, 0), (0, 0, 0), (4, 0, 0), (6, 0, 0), (12, 0, 0)), arms('R', -60, 18, 10, 60), arms('L', -60, 18, 10, 60))
# down on one knee, something laid on the ground
KNEEL = on(STAND, body((0, -21, 2), (10, 0, 0), (20, 0, 0), (18, 0, 0), (4, 0, 0)), arms('R', -48, 12, 4, 16, (0, 0, 0)), arms('L', -48, 12, 4, 20, (0, 0, 0)), legs('R', 6, 96, 6, (50, 0, 0)), legs('L', -86, 86, 8))
# something held out in both hands
OFFER = on(STAND, body((0, -1, 2), (0, 0, 0), (6, 0, 0), (8, 0, 0), (-4, 0, 6)), arms('R', -54, 16, 2, 38, UP), arms('L', -54, 16, 2, 38, (-30, 0, 0)), legs('L', -12, 10, 5), legs('R', 6, 2, 5))
# a hand on somebody's shoulder beside one (their right side is his left)
PAT = on(STAND, body((0, 0, 0), (0, 0, 0), (0, 0, 0), (2, 6, 0), (4, 16, 0)), arms('L', -70, -10, 52, 16, (0, 0, 0)))
PAT_ON = on(PAT, arms('L', -60, -10, 48, 22, (0, 0, 0)))
# arms round the neighbours, and all sway
ROUND_L = on(STAND, body((0, -1, 0), (0, 0, 5), (2, 0, 2), (2, 0, 2), (2, 0, 6)), arms('R', -40, -10, 72, 26), arms('L', -40, -10, 72, 26), legs('R', 0, 4, 9), legs('L', 0, 4, 9))
ROUND_R = on(ROUND_L, body((0, -1, 0), (0, 0, -5), (2, 0, -2), (2, 0, -2), (2, 0, -6)))
# a sneeze: it comes, it comes, and it is out
SNIFF = on(STAND, body((0, 1, -1), (0, 0, 0), (-8, 0, 0), (-14, 0, 0), (-26, 0, 0)), arms('R', -40, 30, 10, 96), arms('L', -40, 30, 10, 96))
SNEEZE = on(STAND, body((0, -8, 4), (8, 0, 0), (28, 0, 0), (30, 0, 0), (20, 0, 0)), arms('R', 24, 0, 34, 40), arms('L', 24, 0, 34, 40), legs('R', 2, 26, 8), legs('L', -26, 30, 8))
# over on the seat of the trousers, the legs in the air for a moment
TIP = on(STAND, body((0, -20, -10), (-34, 0, 0), (-6, 0, 0), (4, 0, 0), (12, 0, 0)), arms('R', -70, 0, 60, 20), arms('L', -70, 0, 60, 20), legs('R', -70, 30, 14, (0, 0, 0)), legs('L', -50, 40, 14, (0, 0, 0)))
SAT = on(STAND, body((0, -39, -10), (-10, 0, 0), (8, 0, 0), (8, 0, 0), (-4, 0, 0)), arms('R', 36, 0, 22, 8, (-60, 0, 0)), arms('L', 36, 0, 22, 8, (-60, 0, 0)), legs('R', -80, 6, 16, (0, 0, 0)), legs('L', -88, 26, 16, (0, 0, 0)))
# an arm back and something thrown; both hands up and it is caught
WIND = on(STAND, body((0, 0, -3), (0, 0, 0), (-4, 12, 0), (-8, 24, 0), (0, -28, 0)), arms('R', -120, -30, 40, 80, (0, 0, 0)), arms('L', -70, 0, 8, 20), legs('R', 14, 10, 6), legs('L', -24, 14, 6))
LETS = on(STAND, body((0, -3, 4), (0, 0, 0), (12, -8, 0), (14, -22, 0), (-10, 22, 0)), arms('R', -70, 20, 0, 6, (20, 0, 0)), arms('L', 6, 0, 24, 40), legs('R', 24, 10, 6), legs('L', -28, 24, 6))
CATCH = on(STAND, body((0, -3, 0), (0, 0, 0), (2, 0, 0), (0, 0, 0), (-14, 0, 0)), arms('R', -112, 14, 4, 40, (-20, 0, 0)), arms('L', -112, 14, 4, 40, (-20, 0, 0)), legs('R', -6, 14, 9), legs('L', -6, 14, 9))
HELD = on(CATCH, body((0, -6, 0), (0, 0, 0), (10, 0, 0), (10, 0, 0), (12, 0, 0)), arms('R', -52, 30, 2, 92, (0, 0, 0)), arms('L', -52, 30, 2, 92, (0, 0, 0)))
# down behind something with the arms over the head, and up out of it
DUCK = on(STAND, body((0, -25, -6), (6, 0, 0), (16, 0, 0), (16, 0, 0), (16, 0, 0)), arms('R', -138, 14, 20, 118), arms('L', -138, 14, 20, 118), legs('R', -84, 112, 12), legs('L', -84, 112, 12))
BOO = on(UPPED, body((0, 6, 2), (0, 0, 0), (-4, 0, 0), (-6, 0, 0), (-14, 0, 0)), arms('R', -150, 0, 42, 20, (-30, 0, 0)), arms('L', -150, 0, 42, 20, (-30, 0, 0)))
# arms wide, a yawn; and asleep on her feet
YAWN = on(STAND, body((0, 2, 0), (0, 0, 0), (-10, 0, 0), (-14, 0, 0), (-26, 0, 0)), arms('R', -150, 0, 46, 60), arms('L', -128, 0, 30, 110))
NODS = on(STAND, body((0, -3, 0), (0, 0, 4), (8, 0, 6), (12, 0, 6), (34, 0, 8)), arms('R', 2, 0, 2, 6), arms('L', 2, 0, 2, 6), legs('R', -4, 10, 4), legs('L', -4, 10, 4))
# a long thing on the shoulder
HAUL = on(STAND, body((0, -1, 0), (0, 0, 0), (6, 0, 4), (6, 0, 6), (-2, -8, -6)), arms('R', -140, 12, 26, 120, (0, 0, 0)), arms('L', -20, 0, 14, 40))

CLIPS = {
    # at work
    'Hammer': Body(1500, [(0, HAMMER_UP), (300, HAMMER_UP), (460, HAMMER_ON), (620, on(HAMMER_ON, arms('R', -66, 6, 4, 32, (22, 0, 0)))), (760, HAMMER_ON), (1500, HAMMER_UP)], loop=True),
    'Read': Body(9000, [(0, READ), (2300, READ2), (4600, READ), (5200, PAGE), (5700, PAGE_ON), (6300, READ), (7600, READ2), (9000, READ)], loop=True, blend=0.35),
    'Stir': Body(9600, [(k * 400, round_(k % 4)) for k in range(17)] + [(6900, TASTE), (8100, on(TASTE, body((0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 8, 0), (-12, -8, 8)))), (8900, POT), (9600, round_(0))], loop=True, blend=0.35),
    'Brew': Body(8000, [(0, FLASK), (900, FLASK), (1100, SHAKE), (1300, FLASK), (1500, SHAKE), (1700, FLASK), (3400, on(FLASK, {'Head': (-16, 8, 0)})), (4200, POUR), (5900, on(POUR, body((0, -1, 1), (0, 0, 0), (9, -6, 0), (11, -8, 0), (16, 0, 0)))), (6600, FLASK), (8000, FLASK)], loop=True, blend=0.35),
    'Steer': Body(6400, [(0, WHEEL), (900, PORT), (2200, PORT), (3200, WHEEL), (4100, STARBOARD), (5400, STARBOARD), (6400, WHEEL)], loop=True, blend=0.3),
    'Point': Body(8600, [(0, SPY), (1800, on(SPY, body((0, 0, 1), (0, 0, 0), (4, 0, 0), (4, -14, 0), (-6, 0, 0)))), (3400, SPY), (3900, THERE), (4300, on(THERE, arms('R', -104, -10, 4, 2))), (4700, THERE), (6600, THERE), (7300, SPY), (8600, SPY)], loop=True, blend=0.35),
    'Chart': Body(8000, [(0, CHART), (1500, CHART_ON), (2600, CHART_ON), (3800, CHART), (4600, THINK), (6700, on(THINK, {'Head': (6, 14, 6)})), (8000, CHART)], loop=True, blend=0.35),
    'Whet': Body(1040, [(0, WHET), (420, WHET_ON), (1040, WHET)], loop=True),
    'Drill': Body(4600, [(0, GUARD), (900, on(GUARD, body((0, -3.8, 0), (0, 0, 0), (7, 0, 0), (7, 14, 0), (-6, -12, 0)))), (1500, BACK), (1700, BACK), (1880, THROUGH, 'snap'), (2400, THROUGH), (3200, GUARD), (4600, GUARD)], loop=True, blend=0.3),
    'Drum': Body(1800, [(0, BEAT), (150, BEAT_R), (400, BEAT_L), (620, BEAT_R), (760, BEAT_L), (900, BEAT_R), (1150, BEAT_L), (1400, BEAT_R), (1800, BEAT)], loop=True),
    # passing the time
    'Perch': Body(4400, [(0, SEAT), (2200, SEAT2), (4400, SEAT)], loop=True, blend=0.3),
    'Eat': Body(5200, [(0, EAT), (600, BITE), (1050, BITE), (1600, CHEW), (1900, on(CHEW, {'Head': (-5, 8, 0)})), (2200, CHEW), (2500, on(CHEW, {'Head': (-5, -8, 0)})), (3100, EAT), (3600, BITE), (4000, BITE), (4600, CHEW), (5200, EAT)], loop=True, blend=0.35),
    'Fish': Body(12000, [(0, ROD), (2400, ROD2), (4800, ROD), (7200, ROD2), (8800, ROD), (9100, PULL), (9500, on(PULL, body((0, -5, -4), (0, 0, 0), (-8, 0, 0), (-10, 4, 0), (4, 0, 0)))), (9900, PULL), (10900, ROD), (12000, ROD)], loop=True, blend=0.4),
    'Wall': Body(11000, [(0, WALL), (2600, WALL2), (4800, WALL2), (6600, WALL3), (9000, WALL3), (11000, WALL)], loop=True, blend=0.4),
    'Doze': Body(5600, [(0, DOZE), (2800, DOZE2), (5600, DOZE)], loop=True, blend=0.4),
    # in the scenes
    'Heave': Body(900, [(0, UNDER), (260, UPPED), (520, UPPED), (900, UNDER)], loop=True, blend=0.12),
    'Flung': Body(700, [(0, AIR), (350, AIR2), (700, AIR)], loop=True, blend=0.12),
    'Bears': top(1000, [(0, BEARS), (500, on(BEARS, body((0, 0, 0), (0, 0, 0), (3, 0, 0), (2, 0, 0), (4, 0, 0)))), (1000, BEARS)]),
    'Rides': Body(900, [(0, RIDES), (450, RIDES2), (900, RIDES)], loop=True),
    'Bow': Body(2300, [(0, STAND), (600, BOW), (1500, BOW), (2300, STAND)]),
    'Ring': Body(760, [(0, RING_L), (190, RING_M), (380, RING_R), (570, RING_M), (760, RING_L)], loop=True, blend=0.15),
    'Wide': Body(3000, [(0, SO), (500, WIDE), (1000, WIDE), (1400, WIDER), (1700, WIDE), (2000, WIDER), (2500, WIDE), (3000, WIDE)], blend=0.2),
    'Kneel': Body(2600, [(0, STAND), (600, KNEEL), (1000, on(KNEEL, arms('R', -40, 12, 4, 8))), (1900, KNEEL), (2600, STAND)]),
    'Offer': Body(2400, [(0, OFFER), (1200, on(OFFER, body((0, -1.6, 2), (0, 0, 0), (7, 0, 0), (9, 0, 0), (-6, 0, 6)))), (2400, OFFER)], loop=True, blend=0.35),
    'Pat': Body(2200, [(0, PAT), (260, PAT_ON), (520, PAT), (780, PAT_ON), (1040, PAT), (2200, PAT)], loop=True, blend=0.3),
    'Sway': Body(2400, [(0, ROUND_L), (1200, ROUND_R), (2400, ROUND_L)], loop=True, blend=0.35),
    'Sneeze': Body(2200, [(0, STAND), (420, SNIFF), (760, SNIFF), (1000, on(SNIFF, body((0, 2, -2), (0, 0, 0), (-10, 0, 0), (-18, 0, 0), (-32, 0, 0)))), (1120, SNEEZE, 'snap'), (1400, SNEEZE), (2200, STAND)]),
    'Tumble': Body(1500, [(0, STAND), (260, on(STAND, arms('R', -60, 0, 80, 10), arms('L', -20, 0, 80, 10), body((0, 0, -4), (-10, 0, 8), (0, 0, 0), (0, 0, 0), (-6, 0, 0)))), (560, TIP), (760, SAT), (900, on(SAT, body((0, -37, -10), (-14, 0, 0), (4, 0, 0), (4, 0, 0), (-10, 0, 0)))), (1100, SAT), (1500, SAT)]),
    'Sat': Body(3000, [(0, SAT), (1500, on(SAT, {'Head': (-2, 14, 0)})), (3000, SAT)], loop=True),
    'Throw': Body(1100, [(0, STAND), (300, WIND), (430, WIND), (560, LETS, 'snap'), (760, LETS), (1100, STAND)]),
    'Catch': Body(1500, [(0, STAND), (260, CATCH), (560, CATCH), (700, HELD), (1500, HELD)]),
    'Duck': Body(1400, [(0, DUCK), (700, on(DUCK, body((0, -26, -6), (6, 0, 0), (18, 0, 0), (18, 0, 0), (18, 0, 0)))), (1400, DUCK)], loop=True, blend=0.12),
    'Boo': Body(1500, [(0, DUCK), (200, BOO, 'snap'), (420, on(BOO, body((0, 0, 0), (0, 0, 0), (-4, 0, 0), (-6, 0, 0), (-14, 0, 0)))), (640, BOO), (900, BOO), (1500, STAND)]),
    'Yawn': Body(2600, [(0, STAND), (700, YAWN), (1700, YAWN), (2600, STAND)]),
    'Nods': Body(3200, [(0, NODS), (1500, on(NODS, body((0, -4, 0), (0, 0, 6), (11, 0, 8), (16, 0, 8), (40, 0, 10)))), (1800, on(NODS, {'Head': (6, 0, 0)})), (2300, NODS), (3200, NODS)], loop=True, blend=0.4),
    'Haul': top(1000, [(0, HAUL), (1000, HAUL)]),
    'Tray': top(1000, [(0, OFFER), (1000, OFFER)]),
    'Hop': Body(620, [(0, on(STAND, body((0, -6, 0), (0, 0, 0), (6, 0, 0), (6, 0, 0), (-10, 0, 0)), arms('R', -40, 0, 30, 60), arms('L', -40, 0, 30, 60), legs('R', -20, 36, 6), legs('L', -20, 36, 6))),
                      (180, on(UPPED, body((0, 14, 0), (0, 0, 0), (-6, 0, 0), (-8, 0, 0), (-14, 0, 0)))), (400, on(UPPED, body((0, 2, 0), (0, 0, 0), (-4, 0, 0), (-6, 0, 0), (-12, 0, 0)))), (620, on(STAND, body((0, -6, 0), (0, 0, 0), (6, 0, 0), (6, 0, 0), (-10, 0, 0)), arms('R', -40, 0, 30, 60), arms('L', -40, 0, 30, 60), legs('R', -20, 36, 6), legs('L', -20, 36, 6)))], loop=True, blend=0.12),
}
