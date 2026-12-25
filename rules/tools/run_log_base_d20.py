"""Whole journeys that set off from home, in words (rules/base.py): one of each kind of pack below, a line a step. HomePackTest reads the first
line of each, plays the same in Java and holds it to the rest:

    python3 rules/tools/run_log_base_d20.py > rules/traces/d20/run_log_base.txt

The words after "seed" are run_log_journey_d20.py's own: any one of these journeys comes again, with every roll, from
    python3 rules/tools/run_log_journey_d20.py SET=foes foot=1 rolls=1 seeds=<n> <the words>"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FULL = "burdens=haste+elites+night+bosses+dice+falls+late"
PACKS = (
    "base=none",
    "base=none RD.HOME=1",
    "base=yard:3",
    "base=yard:3 RD.HOME=1 burdens=night",
    "base=library:1 first=Tank:Slam,Warrior:Sunder,Mage:Black_Hole,Healer:Ward",
    "base=library:3 first=Mage:Frost_Bolt form=Mage:Frost_Bolt:Splinterfrost",
    "base=library:2 form=Warrior:Heavy_Blow:Avalanche burdens=falls SLIP=0.5",
    "base=kitchen:1 meals=soup",
    "base=kitchen:1 meals=roast RD.HOME=1",
    "base=kitchen:1 meals=stew",
    "base=kitchen:3 meals=pie+cake RD.HOME=1",
    "base=kitchen:3 meals=tea+soup burdens=dice",
    "base=still:3 bottles=2 RD.HOME=1 SLIP=0.5",
    "base=light:3 turn=trader",
    "base=light:2 turn=shrine burdens=haste",
    "base=light:2 turn=place",
    "base=light:2 turn=elite burdens=elites",
    "base=half meals=pie bottles=2 burdens=late RD.HOME=1",
    "base=all meals=roast+stew bottles=2 turn=trader burdens=bosses RD.HOME=1",
    "base=all meals=soup+roast bottles=2 turn=shrine %s RD.HOME=1" % FULL,
    "base=all meals=stew+tea bottles=2 turn=elite %s RD.HOME=1 SLIP=0.5" % FULL,
    "base=none %s SLIP=0.5" % FULL,
    # with the treasure (rules/things.py)
    "THINGS=1 base=none lands=0",
    "THINGS=1 base=forge:3 weapons=Tank:Heavy_Mace,Warrior:Long_Spear,Mage:Quick_Wand,Healer:Bell_Mace lands=0 RD.HOME=1",
    "THINGS=1 base=forge:2 weapons=Tank:Wall_Shield,Mage:Crystal_Staff burdens=chests+falls lands=3 SLIP=0.5",
    "THINGS=1 base=still:3,hall:3 bottles=Firepot+Red_Bottle relics=Feast_Bell+Golem's_Heart lands=2 RD.HOME=1 SLIP=0.5",
    "THINGS=1 base=still:2,hall:2 bottles=Smelling_Salts+Thunder_Jar relics=Thorn_Rose burdens=late",
    "THINGS=1 base=all meals=roast+stew bottles=Fog_Bottle+Blue_Bottle weapons=Warrior:Twin_Daggers,Healer:Lamp_Staff relics=Void_Eye+Chief's_Horn turn=trader "
    "burdens=chests+bosses lands=6 RD.HOME=1",
    "THINGS=1 base=all meals=tea+soup bottles=2 weapons=Mage:Spellbook relics=Stone_Crown turn=elite %s+chests RD.HOME=1 SLIP=0.5" % FULL,
)

if __name__ == "__main__":
    for i, words in enumerate(PACKS):
        print(subprocess.run([sys.executable, os.path.join(HERE, "run_log_journey_d20.py"), "SET=foes", "foot=1", "seeds=%d" % (i + 1)] + words.split(),
                             capture_output=True, text=True, check=True).stdout, end="")
