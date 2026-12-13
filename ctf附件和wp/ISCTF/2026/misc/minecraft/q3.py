import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
import nbt
S = os.path.join(B, "saves", "ISCTF")
for rel in [r"level.dat", r"level.dat_old",
            r"data\minecraft\ender_dragon_fight.dat"]:
    pass
files = [
 r"level.dat", r"level.dat_old",
 r"data\minecraft\custom_boss_events.dat",
 r"data\minecraft\game_rules.dat",
 r"data\minecraft\random_sequences.dat",
 r"data\minecraft\scheduled_events.dat",
 r"data\minecraft\stopwatches.dat",
 r"data\minecraft\world_gen_settings.dat",
 r"dimensions\minecraft\the_end\data\minecraft\ender_dragon_fight.dat",
]
for rel in files:
    p = os.path.join(S, rel)
    print("="*70); print(rel, os.path.getsize(p))
    try:
        print(json.dumps(nbt.load(p), ensure_ascii=False, default=str)[:1500])
    except Exception as e:
        print("FAIL", e, open(p,"rb").read()[:120])
print("="*70)
print("advancements json:", open(os.path.join(S, r"players\advancements\a01e3843-e521-3998-958a-f459800e4d11.json"), encoding="utf-8").read())
print("stats json:", open(os.path.join(S, r"players\stats\a01e3843-e521-3998-958a-f459800e4d11.json"), encoding="utf-8").read())
