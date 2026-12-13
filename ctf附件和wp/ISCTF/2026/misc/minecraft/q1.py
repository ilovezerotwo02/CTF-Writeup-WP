import sys, os, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
import nbt

for rel in [
    r".minecraft\saves\ISCTF\level.dat",
    r".minecraft\saves\ISCTF\level.dat_old",
    r".minecraft\saves\ISCTF\data\minecraft\custom_boss_events.dat",
    r".minecraft\saves\ISCTF\data\minecraft\game_rules.dat",
    r".minecraft\saves\ISCTF\data\minecraft\random_sequences.dat",
    r".minecraft\saves\ISCTF\data\minecraft\scheduled_events.dat",
    r".minecraft\saves\ISCTF\data\minecraft\stopwatches.dat",
    r".minecraft\saves\ISCTF\data\minecraft\weather.dat",
    r".minecraft\saves\ISCTF\data\minecraft\world_clocks.dat",
    r".minecraft\saves\ISCTF\data\minecraft\world_gen_settings.dat",
    r".minecraft\saves\ISCTF\dimensions\minecraft\the_end\data\minecraft\ender_dragon_fight.dat",
]:
    p = os.path.join(B, rel)
    print("=" * 70)
    print(rel, os.path.getsize(p) if os.path.exists(p) else "MISSING")
    if not os.path.exists(p): continue
    try:
        v = nbt.load(p)
        print(json.dumps(v, ensure_ascii=False, default=str)[:2000])
    except Exception as e:
        raw = open(p, "rb").read()
        print("nbt fail:", e)
        print("raw:", raw[:200])
