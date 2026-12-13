import sys, os, wave, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets"
OUTD = r"D:\桌面\笔记\src\isctf\misc\minecraft\wave"
os.makedirs(OUTD, exist_ok=True)

def load(path):
    w = wave.open(path, "rb")
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype="<i2").astype(np.float64)
    if ch == 2: a = a.reshape(-1, 2)
    return a, sr, ch

def save_img(arr, path, scale=1):
    """arr: 2D float in [-1,1]"""
    a = np.clip(arr, -1, 1)
    img = ((a * 0.5 + 0.5) * 255).astype(np.uint8)
    Image.fromarray(img, "L").save(path)

def render_matrix(x, W, H, path):
    """把 1D 样本铺成 W x H 矩阵（按行推进）"""
    need = W * H
    if len(x) < need:
        x = np.pad(x, (0, need - len(x)))
    m = x[:need].reshape(H, W)
    peak = np.max(np.abs(m)) or 1.0
    save_img(m / peak, path)

def render_wave(x, W, path, H=600):
    """经典波形图：每列取 min/max"""
    n = len(x)
    seg = n // W
    img = np.zeros((H, W), dtype=np.float64)
    for i in range(W):
        seg_data = x[i*seg:(i+1)*seg]
        if len(seg_data) == 0: continue
        lo, hi = seg_data.min(), seg_data.max()
        y0 = int((1 - (hi * 0.5 + 0.5)) * (H - 1))
        y1 = int((1 - (lo * 0.5 + 0.5)) * (H - 1))
        img[max(0, min(y0, y1)):min(H, max(y0, y1) + 1), i] = 1.0
    save_img(img * 2 - 1, path)

for name in ("ham", "dy"):
    p = os.path.join(BASE, name + ".wav")
    a, sr, ch = load(p)
    mono = a.mean(axis=1) if ch == 2 else a
    mono = mono / (np.max(np.abs(mono)) or 1)
    print("%s: n=%d sr=%d ch=%d dur=%.2fs" % (name, len(mono), sr, ch, len(mono)/sr))

    render_wave(mono, 2400, os.path.join(OUTD, name + "_wave.png"))
    print("  wave ok")

    # 样本矩阵：宽=1000，行数自适应
    for W in (800, 1000, 1200, 1600):
        H = len(mono) // W
        render_matrix(mono, W, H, os.path.join(OUTD, "%s_matrix_%d.png" % (name, W)))
    print("  matrix ok")

    # 每 1024 样本一行的“示波器”视图（常见 MC 音频隐写手法）
    BLK = 1024
    H = len(mono) // BLK
    m = mono[:H*BLK].reshape(H, BLK)
    m = m / (np.max(np.abs(m)) or 1)
    save_img(m, os.path.join(OUTD, "%s_osc1024.png" % name))
    print("  osc1024 ok (H=%d)" % H)

    # 幅度包络按行
    env = np.abs(mono)
    for W in (1000,):
        H = len(env)//W
        m = env[:H*W].reshape(H, W)
        m = m / (m.max() or 1)
        save_img(m * 2 - 1, os.path.join(OUTD, "%s_env_%d.png" % (name, W)))
    print("  env ok")

print("\nfiles:")
for f in sorted(os.listdir(OUTD)):
    print("  %-28s %d B" % (f, os.path.getsize(os.path.join(OUTD, f))))
