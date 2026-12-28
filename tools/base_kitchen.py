"""Cobb's kitchen, low and long: a roof of golden thatch, an oven of pale stone that smokes, a striped cloth, and the long table where the band eats.

1  the oven, a counter under a striped cloth, a table for four
2  a long house with yellow walls, a hatch to the green under its cloth, the round oven at its end, a table for everybody
3  a loft with lit windows rides on its ridge, hams and herbs hang in it, and over the table, now twice as long as Cobb is patient, lanterns on ropes from post to post
"""
from homekit import EAST, NORTH, SOUTH, WEST, cell, pick

OPEN = '*Furniture_Village_Door_State_Definitions_OpenDoorIn'       # it stands open: people go in and out
LONG, DEEPER = 5, 4
THATCH, CLOTH = 'Wood_Softwood_Roof', 'Cloth_Modern_Orange_Roof'
YELLOW = 'Soil_Clay_Smooth_Yellow2'
FOOT = [('Rock_Stone_Cobble', 5), ('Rock_Stone_Cobble_Mossy', 2)]
OVEN = [('Rock_Lime_Cobble', 5), ('Rock_Stone_Cobble', 2)]
FLOOR = [('Soil_Pathway', 6), ('Rock_Lime_Cobble', 3), ('Soil_Dirt', 1)]
POT, SMOKE, COOK = 'Fragment_Rpg_Pot', 'Fragment_Rpg_Smoke', 'Bench_Cooking'
DISHES = ['Food_Bread', 'Food_Cheese', 'Food_Pie_Meat', 'Deco_Mug', 'Food_Salad_Berry', 'Food_Vegetable_Cooked', 'Deco_Mug', 'Food_Pie_Apple']


def kitchen(b, level):
    from home_base import drawing, plot
    if level == 0:
        plot(b, -5, -8, 5, -1, [(-4, -4)])
        b.box(2, 1, -6, 4, 1, -5, 'Rock_Lime_Cobble')
        b.put(3, 2, -6, 'Rock_Lime_Cobble')
        b.put(-3, 1, 1, POT)                                                  # as he has had it since the first evening: a pot, a barrel, a loaf
        b.put(-5, 1, 1, 'Furniture_Tavern_Barrel')
        b.put(-5, 1, 2, 'Furniture_Ancient_Sack')
        b.put(-1, 1, -3, 'Furniture_Village_Crate')
        b.put(-1, 2, -3, 'Food_Bread')
        drawing(b, 2, 1)
        b.keeps(-2.5, 1, .2, -2.5, 6, 'stir')
        return
    b.apron(-4, 0, 6, 5, FLOOR, .7)
    b.put(-2, 1, 1, POT)
    b.touches(-1.5, 1.3, 1.5, 2.1)
    b.keeps(-1.5, 1, .35, -1.5, 6, 'stir')
    b.put(-4, 1, 1, 'Furniture_Tavern_Barrel')
    b.put(-4, 1, 0, 'Furniture_Ancient_Sack')
    [None, hearth, house, great][level](b)


def long_table(b, x0, tables):
    """Tables side by side along x, a bench before and one behind, what there is to eat, and a seat at each for whoever is hungry."""
    for k in range(tables):
        x = x0 + 2 * k
        b.put(x, 1, 3, 'Furniture_Tavern_Table')
        b.put(x + 1, 1, 2, 'Furniture_Tavern_Bench', NORTH)
        b.put(x + 1, 1, 5, 'Furniture_Tavern_Bench', SOUTH)
        for a, z in ((0, 3), (1, 4)):
            b.put(x + a, 2, z, DISHES[(2 * k + a) % len(DISHES)])
        b.uses('eat', x + 1, 1, 2.5, x + 1, 4)
        b.uses('eat', x + 1, 1, 5.5, x + 1, 4)
    b.goal('table', x0 + .5, 1, 6.5)


def oven(b, x, z, y1):
    """A dome of pale stone three wide with fire in its mouth, and its chimney."""
    b.box(x - 1, 1, z - 1, x + 1, 3, z + 1, OVEN)
    b.put(x, 1, z + 1, 'Rock_Volcanic_Cracked_Lava')
    b.put(x, 2, z + 1, 'Fragment_Rpg_Fire')
    for a in (-1, 0, 1):
        b.put(x + a, 4, z + 1, 'Rock_Lime_Cobble_Stairs', SOUTH)
    b.box(x - 1, 4, z - 1, x + 1, 4, z, 'Rock_Lime_Cobble')
    b.box(x, 5, z - 1, x, y1, z - 1, OVEN)
    b.put(x, y1 + 1, z - 1, 'Rock_Lime_Cobble_Half')
    b.put(x, y1 + 2, z - 1, SMOKE)


def hearth(b):
    for x in range(-5, 6):
        for z in range(-7, 0):
            if cell(41, x, z) < .85:
                b.put(x, 0, z, pick(FLOOR, cell(42, x, z)))
    oven(b, 4, -6, 8)
    # the cloth on its six posts, orange and white, open to all sides
    for x in (-5, 0, 5):
        for z in (-4, -1):
            b.post(x, 1, z, 3, 'Wood_Softwood_Beam')
    for z in (-4, -1):
        b.box(-5, 4, z, 5, 4, z, 'Wood_Softwood_Beam', LONG)
    b.gable(-5, 5, -4, -1, 4, CLOTH, over=0, out=0)
    for x in range(-5, 6):
        b.put(x, 3, 0, CLOTH + '_Vertical_Flap', SOUTH)
    b.box(-2, 4, -3, -2, 4, -2, 'Wood_Softwood_Beam', DEEPER)
    b.lamp(-2, 3, -3)
    # the counter he serves over
    b.put(-3, 1, -2, 'Furniture_Village_Counter')
    b.put(-1, 1, -2, 'Furniture_Village_Counter')
    for k, n in enumerate(('Food_Bread', 'Food_Cheese', 'Plant_Crop_Tomato_Item', 'Food_Pie_Pumpkin')):
        b.put(-4 + k, 2, -2, n)
    b.put(0, 1, -6, COOK)
    b.put(-4, 1, -5, 'Furniture_Village_Crate')
    b.put(-4, 2, -5, 'Plant_Crop_Pumpkin_Item')
    b.put(-3, 1, -6, 'Furniture_Village_Crate')
    b.put(-2, 1, -6, 'Furniture_Tavern_Barrel')
    long_table(b, 1, 2)
    b.goal('oven', 2.5, 1, -2.5)


def walls(b, high):
    """Yellow walls between posts of oak on a foot of stone; in front a door, and a hatch four wide with a sill to serve over."""
    for x in range(-6, 4):
        for z in range(-7, 0):
            edge = x in (-6, 3) or z in (-7, -1)
            b.put(x, 0, z, 'Rock_Lime_Brick_Smooth' if (x + z) % 2 else 'Wood_Hardwood_Planks')
            if not edge:
                continue
            post = x in (-6, -4, 1, 3) and z in (-7, -1) or x in (-6, 3) and z == -4
            for y in range(1, high + 1):
                b.put(x, y, z, 'Wood_Hardwood_Planks' if y == high else 'Wood_Oak_Trunk' if post else pick(FOOT, cell(43, *b.to(x, y, z))) if y == 1 else YELLOW)
    for x in range(-3, 1):
        b.cut(x, 2, -1, x, 3, -1)
        b.put(x, 1, -1, 'Wood_Goldenwood_Planks')
    b.cut(2, 1, -1, 2, 2, -1)
    b.put(2, 1, -1, OPEN, SOUTH)


def dome(b, x, z, y1):
    """The round oven at the end of the house, its mouth to the green: fire in it, and a chimney with a collar of copper."""
    for y, r in ((1, 1.6), (2, 1.6), (3, 1.6), (4, 1.1)):
        for a in range(-1, 2):
            for c in range(-2, 2):
                if a * a + (c + .5) ** 2 <= r * r + .3:
                    b.put(x + a, y, z + c, pick(OVEN, cell(44, *b.to(x + a, y, z + c))))
    for a, c, r in ((-1, 1, SOUTH), (0, 1, SOUTH), (1, 1, SOUTH), (1, 0, EAST), (1, -1, EAST), (0, -2, NORTH)):
        b.put(x + a, 4, z + c, 'Rock_Lime_Cobble_Stairs', r)
    b.put(x, 1, z + 1, 'Rock_Lime_Brick_Smooth')
    b.put(x, 2, z + 1, 'Fragment_Rpg_Fire')
    b.put(x, 2, z, 'Rock_Volcanic_Cracked_Lava')
    for y in range(5, y1 + 1):
        b.put(x, y, z - 1, pick(OVEN, cell(45, x, y, z)))
    b.put(x, y1 + 1, z - 1, 'Metal_Copper_Pipe_Large_Mouthpiece')
    b.put(x, y1 + 2, z - 1, SMOKE)


def room(b):
    """Inside: the stove, shelves, sacks, a table with dough on it."""
    b.put(0, 1, -6, COOK)
    b.put(2, 1, -6, 'Furniture_Tavern_Barrel')
    b.put(2, 2, -6, 'Food_Cheese')
    for y in (1, 2):
        b.put(-5, y, -6, 'Furniture_Village_Shelf_Full')
        b.put(-3, y, -6, 'Furniture_Village_Shelf_Full')
    b.put(-5, 1, -4, 'Ingredient_Flour')
    b.put(-5, 1, -3, 'Furniture_Ancient_Sack')
    b.put(-4, 1, -6, 'Furniture_Village_Crate')
    b.put(-4, 2, -6, 'Plant_Crop_Carrot_Item')
    b.put(2, 1, -4, 'Furniture_Village_Crate')
    b.put(2, 2, -4, 'Plant_Crop_Lettuce_Item')
    b.put(-2, 1, -5, 'Furniture_Village_Table')
    b.put(-2, 2, -5, 'Ingredient_Dough')
    b.put(-1, 2, -4, 'Food_Egg')
    b.put(-2, 2, -4, 'Ingredient_Spices')
    b.goal('kitchen', 1.5, 1, -2.5)


def house(b):
    walls(b, 4)
    room(b)
    for k, y in ((0, 5), (1, 6)):                                             # a low roof: one up for every two in
        for x in range(-7, 5):
            b.put(x, y, -8 + 2 * k, THATCH + '_Shallow', NORTH)
            b.put(x, y, 0 - 2 * k, THATCH + '_Shallow', SOUTH)
    for x in range(-7, 5):
        b.put(x, 7, -4, THATCH + '_Flat')
    for x in (-6, 3):                                                         # its two ends
        for z in range(-6, -1):
            b.put(x, 5, z, 'Wood_Oak_Trunk' if z == -4 else YELLOW)
        b.put(x, 6, -4, 'Wood_Oak_Trunk')
    b.box(-5, 5, -4, 2, 5, -4, 'Wood_Hardwood_Beam', LONG)
    b.lamp(-3, 4, -4)
    b.lamp(1, 4, -4)
    dome(b, 5, -3, 9)
    for x in range(-4, 2):                                                    # the striped cloth over the hatch
        b.put(x, 4, 1, CLOTH + '_Shallow', SOUTH)
    for z in (-3, -5):
        b.window(-6, 2, z, WEST, high=2)
    b.window(-2, 2, -7, NORTH, high=2)
    b.window(1, 2, -7, NORTH, high=2)
    long_table(b, 1, 3)
    b.put(3, 1, 0, 'Furniture_Village_Planter')
    b.put(3, 2, 0, 'Plant_Flower_Common_Orange')
    b.put(-5, 1, 0, 'Furniture_Village_Planter')
    b.put(-5, 2, 0, 'Plant_Flower_Common_Yellow')
    b.put(2, 4, 0, 'Wood_Hardwood_Beam', DEEPER)                              # his sign on its arm
    b.put(2, 4, 1, 'Wood_Hardwood_Beam', DEEPER)
    b.put(2, 3, 1, 'Fragment_Rpg_Sign_Cook', EAST)


def great(b):
    house(b)
    # the loft: a second, smaller house on the ridge, its gables to both ends, windows that glow to the green
    x0, x1, z0, z1 = -5, 1, -6, -2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            post = x in (x0, x1) and z in (z0, z1) or z in (z0, z1) and x == -2
            for y in range(6, 10):
                if edge:
                    b.put(x, y, z, 'Wood_Hardwood_Planks' if y == 9 else 'Wood_Oak_Trunk' if post else YELLOW)
                elif y > 6:
                    b.cut(x, y, z, x, y, z)
                else:
                    b.put(x, 6, z, 'Wood_Softwood_Planks')
    for x in (-4, -1):                                                        # two pairs of lit windows, front and back
        for z in (z0, z1):
            b.box(x, 7, z, x + 1, 8, z, 'Rock_Crystal_Yellow_Block' if z == z1 else YELLOW)
    ends = lambda x, y, z: 'Wood_Oak_Trunk' if z == -4 else YELLOW
    top = b.gable(x0, x1, z0, z1, 10, THATCH, ends=ends)
    b.put(-2, top + 1, -4, 'Rock_Gold_Brick_Wall')                            # and a gold fish for the wind over it
    b.put(-2, top + 2, -4, 'Rock_Gold_Brick_Beam', LONG)
    # what hangs in the kitchen
    for k, x in enumerate((-4, -2, 0)):
        b.put(x, 4, -5, ('Plant_Vine_Red_Hanging', 'Plant_Vine_Green_Hanging', 'Plant_Vine_Red_Hanging')[k])
    b.put(-5, 1, -5, 'Furniture_Tavern_Barrel')
    b.put(-5, 2, -5, 'Food_Cheese')
    # three posts round the table, ropes from one to the next, and lanterns on them
    for x, z in ((0, 2), (8, 2), (8, 7)):
        b.post(x, 1, z, 4, 'Wood_Hardwood_Beam')
    for x in range(1, 8):
        b.put(x, 4, 2, 'Deco_Rope', LONG)
    for z in range(3, 7):
        b.put(8, 4, z, 'Deco_Rope', DEEPER)
    for x, z in ((2, 2), (6, 2), (8, 5)):
        b.lamp(x, 3, z)
    b.put(-4, 3, 1, 'Fragment_Rpg_Bell')                                      # the bell he rings, under the cloth by the hatch
    for x in (-6, 3):                                                         # his colours at both ends of the house
        b.banner(x, 4, 0, 'Yellow', 3)
