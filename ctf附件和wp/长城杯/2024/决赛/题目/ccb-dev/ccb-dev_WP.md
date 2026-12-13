---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: ccb-dev
方向: PWN
来源: https://yxfzedu.com/article/12994
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# ccb-dev · 长城杯 2024 决赛

## 题面

决赛 PWN 赛道题。公开材料仅见 yxfzedu 的速览记录，标为「protobuf-c field descriptor 四字段偏移」。

## 技术要点

与 `ez_orw` 同源的技术栈：`protobuf-c` 的 `ProtobufCFieldDescriptor` 结构体布局是本类题的关键。该结构体（libprotobuf-c 1.x）的字段顺序为：

```c
struct ProtobufCFieldDescriptor {
    const char *name;        // +0x00
    uint32_t    id;          // +0x08
    ProtobufCLabel label;    // +0x0c
    ProtobufCType type;      // +0x10
    unsigned    quantifier_offset;  // +0x14
    unsigned    offset;             // +0x18
    const void *descriptor;         // +0x20
    const void *default_value;      // +0x28
    uint32_t    flags;              // +0x30
    unsigned    reserved_flags;     // +0x34
};
```

题目利用点在这四个字段（`quantifier_offset` / `offset` / `descriptor` / `default_value`）的偏移被程序当成可控数据使用，导致越界读写。需要按上述布局在 Ghidra 里建结构体，再对照 `unpack`/`pack` 的取值代码定位。

## 状态

`完整度: 仅题目描述` —— 官方 Release 无本题附件（10 个 asset 已全部核对）。多引擎检索「ccb-dev 长城杯」「2025 CCB final ccb-dev」无独立题解。

## 参考

- yxfzedu《2025 长城杯总决赛题解》 <https://yxfzedu.com/article/12994>（仅题名与「protobuf-c field descriptor 四字段偏移」一句）
