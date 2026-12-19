# ClipNest

**Your Clipboard, Organized.**

一个使用 Python 和 PySide6 编写的 Windows 本地剪贴板历史工具。
保存程序运行期间复制的文本，方便搜索、查看完整内容和重新复制。

[下载 Windows x64 版 v0.3.0](https://github.com/alphameta22/ClipNest/releases/download/v0.3.0/ClipNest-v0.3.0-windows-x64.zip) · [更新说明](https://github.com/alphameta22/ClipNest/releases/tag/v0.3.0) · [English](README.md)

![ClipNest 桌面界面](docs/images/clipnest.png)

*截图来自实际程序，使用人工编写的示例文本，不含个人剪贴板内容。*

## 功能

- 自动监听新的文本复制，最新记录显示在顶部，并显示本地时间。
- 最多保留 100 条记录，自动移除最旧的记录。
- 忽略空文本、纯空白文本和连续相同的记录。
- 按 **Ctrl+Alt+V** 在鼠标附近呼出快捷面板。
- 搜索全文时不区分大小写，列表直接显示关键词附近的片段。
- 列表展示摘要，右侧查看完整文本。
- 重新复制历史文本；程序自己的复制操作不会重复入库。
- 暂停/恢复监听、删除单条记录、一键清空。
- 浅色双栏界面，支持调整窗口大小和两栏宽度。
- 关闭窗口隐藏到系统托盘，后台继续记录，双击托盘图标恢复窗口。
- 托盘菜单提供显示窗口、暂停、恢复与完全退出。
- 双击 `launch.bat` 启动；重复启动会唤回已有窗口。

## 快捷面板

ClipNest 运行时按 **Ctrl+Alt+V**，主窗口隐藏在托盘时也能在鼠标附近呼出小窗。
直接输入关键词搜索全文，按 **↑ / ↓** 选择，按 **Enter** 或单击记录复制完整原文。
回到需要粘贴的位置按 **Ctrl+V** 即可。

<img src="docs/images/quick-panel.png" alt="显示搜索框、最近复制记录和按键提示的快捷面板" width="452">

按 **Esc**、再次按快捷键或切换到其他窗口都能收起面板。复制失败时保留选中记录，可直接重试。
小窗与主窗口共用历史记录和暂停状态，各自的搜索互不影响。

点击主窗口底部的 **Shortcut** 可修改或禁用全局快捷键。建议避开其他软件的常用组合。
如果新组合注册失败，原快捷键仍可用。快捷键被占用或禁用时，仍可用主窗口和托盘菜单中的
**Quick panel** 打开小窗。

## 直接运行 Windows 版

下载 **[ClipNest-v0.3.0-windows-x64.zip](https://github.com/alphameta22/ClipNest/releases/download/v0.3.0/ClipNest-v0.3.0-windows-x64.zip)**，
完整解压后双击 `ClipNest.exe`。请保留旁边的 `_internal` 文件夹。
[发布页](https://github.com/alphameta22/ClipNest/releases/tag/v0.3.0) 提供 `SHA256SUMS.txt` 校验文件。
GitHub 自动生成的“Source code”压缩包只包含源码。

如果旧版仍在运行，请先保存需要保留的内容，再从旧版托盘菜单选择 **Exit ClipNest**。
退出会清空本次运行的历史记录。

程序包包含 Python 和 Qt，已在开发电脑验证启动。**尚未在未安装 Python 的干净 Windows 11 环境完成验收。**

## 源码运行环境

- Windows 11，64 位。
- Python 3.13，64 位；实际开发和测试版本为 3.13.7。
- 第一次安装依赖需要网络；程序运行时不联网。

## 从源码安装与运行

下载仓库 ZIP 后解压，或者使用 Git 克隆仓库。
在**包含本 README 的项目文件夹中**打开 PowerShell，依次执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\launch.bat
```

这些命令直接调用虚拟环境中的 Python，无需激活脚本，也无需修改 PowerShell 执行策略。
依赖只安装到项目的 `.venv` 中，不修改系统 Python。

以后**双击项目根目录的 `launch.bat`** 即可启动。脚本自动定位项目，优先使用 `.venv`，
检查 Python、PySide6 和样式文件，失败时显示中文原因及修复方法。
启动检查时可能短暂出现控制台，检查通过后使用所选环境的 `pythonw.exe` 启动，启动脚本随即结束。
正常使用无需保持 PowerShell 或命令窗口开启；关闭主窗口后仍通过托盘运行。
如果启动后没有出现窗口，或程序意外退出，请在 PowerShell 中运行 `.\launch.bat --debug`。
调试模式保留前台运行和错误输出；默认的独立启动模式无法回传程序启动后的运行错误。
如果不存在 `.venv`，脚本依次尝试 `py -3`、`python`，不会自动安装依赖或修改系统 Python。
请保持项目完整，包含 `clipnest/style.qss`；移动项目后若旧虚拟环境失效，需要重新创建 `.venv`。

## 使用方法

1. 启动后状态显示 **Listening（监听中）**，历史列表为空。
2. 在其他应用中复制文本，它会出现在列表顶部。
3. 选中一条记录，在右侧查看全文，点击 **Copy text（复制文本）** 重新使用。
4. 在左侧搜索框输入关键词，可以搜索完整文本。
5. 复制敏感内容前点击 **Pause（暂停）**，需要继续记录时点击 **Resume（恢复）**。
6. 点击 **Delete（删除）** 删除选中记录，或点击 **Clear all（清空全部）** 一键清空。

阅读某条历史时，新复制的内容不会抢走当前预览。
**关闭窗口会隐藏到系统托盘，保留历史和当前监听状态。**
双击托盘图标、选择 **Show ClipNest（显示窗口）**，或再次启动程序，都可以恢复已有窗口。
Windows 可能把图标放在任务栏的“显示隐藏的图标”箭头中。

托盘提示和菜单会显示 **Listening（监听中）** 或 **Paused（已暂停）**。
菜单提供 **Quick panel（快捷面板）**、**Pause listening（暂停）**、**Resume listening（恢复）** 和
**Exit ClipNest（完全退出）**。只有完全退出才结束进程并清空内存历史。
如果系统托盘不可用，底部会提示“关闭即退出”，避免留下无法操作的后台程序。默认不开机自启动。

## 隐私行为

- 历史内容仅在本地进程内存中保存，不写数据库、不写内容文件、不上传，没有统计追踪或云同步。
- 不把剪贴板文本写入应用调试日志。
- 修改或禁用快捷键后，只有快捷键偏好会写到 `%LOCALAPPDATA%\ClipNest\settings.ini`。
  Windows 负责通知程序已注册的组合键。程序不安装键盘钩子，不记录按键，不保存搜索词，不模拟粘贴。
- 隐藏窗口不会清空历史或自动暂停。复制敏感内容前请从窗口或托盘暂停；用完后可完全退出。
- `%LOCALAPPDATA%\ClipNest\instance.lock` 只保存用于单实例检查的进程信息，不包含剪贴板内容。
  正常退出会移除锁文件，崩溃后由 Qt 检查失效锁。本地进程通信只传递固定的“显示窗口”请求和确认，
  不传递剪贴板内容，不连接外部服务器。
- 启动时不读取原有剪贴板内容；暂停期间不自动读取剪贴板；恢复后只处理新的变化，不补录暂停期间的内容。暂停时仍可手动使用“复制文本”。
- 忽略图片和文件复制，即使文件复制同时带有文本路径也不保存。有纯文本格式的富文本可以记录，预览以纯文本显示。
- **不会自动识别密码或验证码。** 复制敏感内容前请主动暂停。
- 删除、清空、退出只影响 ClipNest 自己的历史，不会清除 Windows 剪贴板、Windows 剪贴板历史或其他剪贴板工具的记录。
  使用“复制文本”写入系统剪贴板的内容，在退出后仍可能保留。
- 释放程序内存不等于取证级安全擦除；操作系统的分页文件和崩溃转储不由 ClipNest 控制。

## 开发与测试

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

普通测试使用离屏 Qt 窗口、模拟剪贴板/托盘、真实子进程测试单实例，以及临时项目测试启动脚本，
不读取或修改系统剪贴板。原生 Windows 快捷键、系统剪贴板和托盘测试默认跳过，需要单独启用。
实际验证结果与操作命令见 [测试记录](docs/TESTING.md)。

仓库包含 Windows + Python 3.13 的 GitHub Actions 测试配置。
本分支的本地测试结果不代表新版已通过远程 CI。

### 构建 Windows EXE

在 Windows 的项目目录中执行：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m tools.build_windows
```

输出入口为 `dist/ClipNest/ClipNest.exe`。分发时需要保留**整个 `dist/ClipNest` 文件夹**，
不能只复制 EXE。脚本使用 PyInstaller 目录式打包，包含 QSS，生成应用图标并保留第三方许可说明。
打包依赖与运行、测试依赖分开，没有安装器、自动更新器或单文件解压机制。
资源配置和干净电脑的验收步骤见 [打包说明](docs/PACKAGING.md)。

代码阅读顺序与关键知识说明见 [开发学习笔记](docs/DEVELOPMENT.zh-CN.md)。

## 项目结构

```text
ClipNest/
├── clipnest/
│   ├── __init__.py             # 版本号
│   ├── main.py                 # QApplication 与启动入口
│   ├── main_window.py          # 窗口、信号与剪贴板交互
│   ├── quick_panel.py          # 快捷搜索、选择与焦点恢复
│   ├── clip_list.py            # 主窗口与小窗共用的历史列表
│   ├── global_shortcut.py      # Windows 快捷键注册和偏好设置
│   ├── shortcut_dialog.py      # 修改或关闭全局快捷键
│   ├── system_tray.py          # 托盘、菜单与监听状态
│   ├── single_instance.py      # 单实例锁与本地恢复窗口请求
│   ├── clipboard_history.py    # 纯 Python 历史规则
│   └── style.qss               # 浅色样式
├── tests/                     # 历史规则、界面、可选 Windows 集成测试
├── tools/                     # 示例截图与 Windows 打包脚本
├── docs/                      # 截图、测试记录、学习笔记
├── .github/workflows/tests.yml
├── requirements.txt
├── requirements-dev.txt
├── requirements-build.txt
├── launch.bat
├── ClipNest.spec
├── README.md
├── README.zh-CN.md
├── .gitignore
└── LICENSE
```

## 技术与工作流程

使用 Python、PySide6/Qt Widgets、pytest 和 Git。

`QClipboard.dataChanged` 发出通知 → 检查内容格式 → `ClipboardHistory.add()`
处理规则 → 更新列表与预览。

历史模块不依赖 GUI，负责容量限制、去重、搜索和删除。
每条记录有稳定 ID，搜索后删除仍能定位正确记录。
程序重新复制时附带一个内部 MIME 标记，避免把自己的复制再次保存。

没有使用 SQLite 或 Windows 原生剪贴板 API。

## 当前限制

- 暂无历史持久化、图片与文件历史、安装器或云同步。
- Windows 可能限制前台窗口切换。如果焦点未自动恢复，请先选中目标窗口再按 Ctrl+V。
- 界面当前为英文，可以记录和展示中文等 Unicode 文本。
- 限制的是 100 条记录，不是总字节数；超大文本可能占用较多内存或影响显示速度。
- 监听依赖来源程序的剪贴板格式，以及 Qt/Windows 的通知；读取失败时会显示提示，并等待下一次变化。
- 目标平台为 Windows 11，尚未验证其他操作系统。

## 参与贡献

欢迎小范围修复和清晰的问题反馈。请提供 Windows、Python、PySide6 版本、复现步骤和人工示例文本。
不要提交真实密码或个人剪贴板内容。提交改动前请运行普通测试。

## 许可证

ClipNest 源代码使用 [MIT License](LICENSE)。PySide6 和 Qt 是独立依赖，分别遵守它们自己的许可证。
Windows 打包版本的依赖说明见 [第三方许可说明](THIRD_PARTY_NOTICES.md)。
