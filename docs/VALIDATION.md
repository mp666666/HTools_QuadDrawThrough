# Validation / 验证记录

## 1.0.2 · Windows · 2026-11-26

Maya 2018 and Maya 2027 each passed 77 core and 7 installer checks. In both Chinese interfaces the new viewport regression exercised the native marking-menu command with Object X symmetry and a Live mesh in front of the editable mesh. Two clicks and Enter split the low mesh from 9 to 11 faces. The Live mesh kept its 36 faces. The test compared rendered colors before and after cutting and checked that returning to Quad Draw kept the same editable mesh.

两个端点均通过 77 项核心检查和 7 项安装检查。在中文 Maya 2018 和 2027 中，新增的视口测试使用原生标记菜单调用的多切割命令。开启对象 X 对称后，在 Live 高模遮挡下点击两条低模边并回车，低模由 9 面变成 11 面，高模保持 36 面。测试比较了工具切换及提交切割前后的实际视口颜色，并确认切回四边形绘制时仍能编辑同一低模。

The viewport checks cover empty selection, a low-poly component, the Live reference alone, and mixed low / Live selection. Each run uses a synthetic scene.
视口测试覆盖空选择、低模组件、仅选 Live 高模及高低模混选四种状态，均使用独立的测试场景。

## 1.0.1 · Windows · 2026-11-26

| Environment / 环境 | Core / 核心 | Installer / 安装 | GUI | Fix regressions / 修复回归 |
| --- | --- | --- | --- | --- |
| Maya 2018 · Python 2.7.11 · Qt 5.6.1 | 77 passed | 7 passed | 33 passed | 9 passed per language |
| Maya 2027 · Python 3.13.9 · Qt 6.8.3 | 77 passed | 7 passed | 33 passed | 9 passed per language |

The 9 fix regressions passed in actual Chinese (`zh_CN`) and English (`en_US`) Maya on both versions. The 33 broader GUI checks, standalone MEL drop / text execution and restart loading passed in English. Japanese UI, intermediate Maya versions and macOS / Linux are not validated.

Fix checks include 24 Quad Draw / Multi-Cut round trips per run across empty, component and highlighted selections; late native target resets; unpaired vertex dragging; picking beyond 30 pixels; and the Windows title-bar close command. Core checks also cover partial topology maps, asymmetric relax / welding, undo and explicit selection changes.

Broader coverage includes layered picking, back-face filtering, symmetry, soft selection, welding, local relax, undo / redo, shelf clicks, Unicode installation paths and upgrades. Published source and the decoded MEL payload match; checksums, local documentation links and removal of personal paths / test output were checked.

GUI suites use separate Maya processes, isolated profiles and synthetic scenes. Qt events target real widgets; the Windows close command is checked through the native system menu. This is not a complete manual Explorer drag-and-drop test. Multi-Cut checks verify its target, overlay setting and switch count, not a full face-cut gesture. Million-face performance, every GPU / DPI layout and arbitrary third-party interactions are outside the test scope.

See [test sources](../tests/) and [running instructions](DEVELOPMENT.md). Local reports, profiles, recordings and model files are not distributed.

两端均在实际中文、英文界面通过 9 项修复回归；英文界面另通过原有 33 项 GUI 检查、独立 MEL 拖入 / 文本执行和重启加载。日文界面、中间 Maya 版本、macOS / Linux 未验证。

每轮修复回归包含三种选择状态下共 24 次 Quad Draw / 多切割往返，检查延迟清空目标、非对称拖点、超过 30 像素拾取和标题栏关闭。核心检查覆盖部分拓扑配对、非对称松弛 / 焊接、撤销及主动切换选择。原有叠层、软选择、工具架和安装检查也已通过。

GUI 使用独立进程、隔离配置和合成场景，通过 Qt 事件测试真实控件；关闭按钮另检查 Windows 系统关闭命令。不代表已手动验证所有拖入环境。Multi-Cut 验证编辑对象、叠色设置和切换次数，未覆盖完整切面手势。百万面性能、全部显卡 / DPI 和第三方工具组合不在验证范围内。

公开源码与解码后的 MEL 负载一致，校验值和文档链接通过检查。包内不含个人路径、本机日志、配置、录屏、缓存或模型。
