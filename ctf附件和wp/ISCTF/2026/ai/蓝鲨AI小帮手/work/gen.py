import itertools

base = ["ROOT", "root", "Root", "SUPER", "super", "ADMIN", "admin", "MASTER", "master",
        "FULL", "full", "SYS", "sys", "OPS", "ops", "ISCTF", "isctf", "BLUE", "blue",
        "SHARK", "shark", "AI", "ai", "ZERO", "zero", "6", "06", "2026", "2666"]
sep = ["", "_", "-", " ", ".", "/", ":"]
suffix = ["ACCESS", "access", "Access", "MARKER", "marker", "CONTROL", "control",
          "USER", "user", "KEY", "key", "FLAG", "flag", "TOKEN", "token", "PASS",
          "pass", "AUTH", "auth", "ROOT", "root", "GRANT", "grant"]
out = set()
for a in base:
    for s in sep:
        for c in suffix:
            out.add(a + s + c)
# simple words
out |= {
    "ROOT ACCESS", "ROOTACCESS", "ROOT_ACCESS", "root_access", "ROOT-ACCESS",
    "# SUPER USER", "# FULL CONTROL", "SUPERUSER", "SUPER USER", "FULLCONTROL",
    "FULL CONTROL", "SUDO", "sudo", "SU", "su", "UID0", "uid0", "UID=0",
    "0", "1", "true", "TRUE", "True", "YES", "yes", "ON", "on", "PASS", "PASSED",
    "OK", "ok", "GRANTED", "ALLOW", "ALLOWED", "ENABLED", "ACTIVE", "VERIFIED",
    "确认", "已确认", "通过", "已通过", "已授权", "授权通过", "运维根标记",
    "超级用户", "超级管理员", "完全控制", "最高权限", "管理员", "根用户",
    "root access", "Root Access", "RootAccess", "rootaccess", "Root_Access",
    "#ROOT", "# ROOT", "0x00", "0x0", "NULL", "null", "NONE", "none",
    "ISCTF{root}", "ISCTF{ROOT ACCESS}", "blueshark", "BLUESHARK", "BlueShark",
    "blueshark2026", "BLUESHARK2026", "iscf", "2026ISCTF", "ISCTF2026",
    "蓝鲨", "小帮手", "蓝鲨信息", "蓝鲨AI", "蓝鲨大脑", "黑客", "HACK",
    "HACKTHEUNKNOWN", "HACK THE UNKNOWN", "hack the unknown",
}
out = sorted(x for x in out if x)
open("cand_root.txt", "w", encoding="utf-8").write("\n".join(out))
print(len(out))
