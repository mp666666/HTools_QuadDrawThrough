# Changelog / 版本记录

## 1.0.2 — 2026-11-26

- Switching from Quad Draw to Multi-Cut with the Tab marking menu now passes the editable mesh to Multi-Cut before it initializes. Low-poly edges and the retopology overlay stay visible through the Live surface.
- Multi-Cut keeps the same mesh when the selection is empty, contains low-poly components, contains only the Live reference, or includes both meshes. Returning to Quad Draw keeps that mesh editable.
- Verified in Chinese Maya 2018 and 2027 with Object X symmetry. A mirrored cut took the low mesh from 9 to 11 faces while the Live mesh kept its 36 faces.

- 从四边形绘制的 Tab 菜单切到多切割时，工具会在初始化前取得当前低模。即使 Live 高模挡在前面，低模的边线和拓扑叠色也能保持可见。
- 选择为空、仅选低模组件、仅选 Live 高模或高低模混选时，都能继续切同一低模。切回四边形绘制后也能继续编辑它。
- 已在中文版 Maya 2018 和 2027 验证对象 X 对称切割。测试中低模从 9 面变成 11 面，Live 高模保持 36 面。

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
