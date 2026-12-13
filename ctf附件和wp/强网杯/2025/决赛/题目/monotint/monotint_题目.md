# monotint / RW · Pwn（Chrome / V8 n-day 复现）

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（看雪 flyyyy）与主办方说明还原的信息。

## 题目形态

- 下发一台**虚拟机**，内含 chrome 启动脚本 + 一段 V8 源码 diff。
- 启动命令：`/opt/chromium.org/chromium/chromium-browser --no-sandbox`
- Chrome 版本 **139.0.7258.128**，V8 **13.9.205.19**，commit 日期 8 月 4 日。
- 题目**未编译 V8 sandbox**（`v8_enable_sandbox = false`），因此只需 render 进程 RCE。
- 目标：弹计算器（证明任意代码执行）。主办方说明：展示机 CPU 为 Intel 14 代，**允许选手自行选择可证明完成任意代码执行的演示方式**。

## diff（两处，来自出题人 patch）

### ① `v8/src/builtins/builtins-object-gen.cc` —— `TF_BUILTIN(ObjectAssign, ObjectBuiltinsAssembler)`

删掉了对 `to` 对象 `properties` 字段的类型检查（原本 `LoadJSReceiverPropertiesOrHash(to)` 后 `GotoIf(TaggedIsSmi(properties), &slow_path)`，并有 CSA_DCHECK 要求是 EmptyFixedArray / PropertyArray）。删除后，`properties` 可以是 smi 或任意对象，快路径会把数据写进不该写的地方。

### ② `v8/src/objects/js-weak-refs.cc` —— `JSFinalizationRegistry::RemoveCellFromUnregisterTokenMap`

```diff
-  CHECK(entry.is_found());
+  DCHECK(entry.is_found());
```

把 `CHECK` 降级为 `DCHECK`，使「找不到 entry」的情况在 release 版不再 abort，而继续用 `entry = -1` 走下去。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。
