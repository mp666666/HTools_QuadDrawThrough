# Changelog / 版本记录

## 1.0.2 — 2026-11-26

- When switching from Quad Draw to Multi-Cut over a Live reference, the native tool initializes with the editable low-poly object so its retopology overlay stays visible.
- 从 Quad Draw 切到多切割时，原生工具在启动时即取得当前低模。在 Live 高模遮挡下，仍能看见拓扑叠色和边线。

## 1.0.1 — 2026-11-26

- Preserve the low-poly target across Quad Draw / Multi-Cut transitions, including component selections and late native refreshes, without replaying tool commands.
- Allow unpaired vertices to move, relax and weld on the picked side while retaining valid symmetry pairs.
- Increase the pick-radius limit from 30 to 300 screen pixels.
- Enable the title-bar close button; closing settings keeps the helper active.

- 修复 Quad Draw / 多切割切换时丢失低模的问题，覆盖点组件选择和延迟刷新，不重复执行工具命令。
- 无对称配对时优先编辑当前侧，支持拖动、松弛和焊接；有效配对继续同步。
- 点拾取上限从 30 扩大到 300 屏幕像素。
- 修复标题栏关闭按钮；关闭设置窗口保持辅助状态。

## 1.0.0 — 2026-11-19

Initial public release. Displayed version: **1.0**.

- Occluded vertex picking / dragging and optional local-surface relax in native Quad Draw.
- Native symmetry, soft-selection and auto-weld settings; whole-stroke undo / redo.
- Automatic mesh detection, shelf single / double click and unassigned hotkey commands.
- Maya 2018–2027 compatibility target, Python 2 / 3, Qt 5 / 6.
- Universal self-contained MEL, readable source, MIT license and English / Chinese documentation.

首次公开版本，界面版本号 **1.0**。

- 原生 Quad Draw 遮挡点拾取 / 拖动与可选局部曲面松弛。
- 读取原生对称、软选择、自动焊接设置，支持整笔撤销 / 重做。
- 自动识别网格、工具架单击 / 双击及未分配按键的快捷命令。
- 适配目标 Maya 2018–2027，兼容 Python 2 / 3、Qt 5 / 6。
- 独立通用 MEL、可阅读源码、MIT 许可证和中英文说明。

[Validation / 验证记录](docs/VALIDATION.md)
