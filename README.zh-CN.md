# ClipNest

**Your Clipboard, Organized.**

一个使用 Python 和 PySide6 编写的 Windows 本地剪贴板历史工具。
保存程序运行期间复制的文本，方便搜索、查看完整内容和重新复制。

[English](README.md)

![ClipNest 桌面界面](docs/images/clipnest.png)

*截图来自实际程序，使用人工编写的示例文本，不含个人剪贴板内容。*

## 功能

- 自动监听新的文本复制，最新记录显示在顶部，并显示本地时间。
- 最多保留 100 条记录，自动移除最旧的记录。
- 忽略空文本、纯空白文本和连续相同的记录。
- 搜索完整内容，不区分大小写。
- 列表展示摘要，右侧查看完整文本。
- 重新复制历史文本；程序自己的复制操作不会重复入库。
- 暂停/恢复监听、删除单条记录、一键清空。
- 浅色双栏界面，支持调整窗口大小和两栏宽度。

这是一个以练习完整开发流程为目标的开源项目。0.1.0 版只处理文本，历史记录只保存在内存中。

## 环境要求

- Windows 11，64 位。
- Python 3.13，64 位；实际开发和测试版本为 3.13.7。
- 第一次安装依赖需要网络；程序运行时不联网。

## 安装与运行

下载仓库 ZIP 后解压，或者使用 Git 克隆仓库。
在**包含本 README 的项目文件夹中**打开 PowerShell，依次执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m clipnest.main
```

这些命令直接调用虚拟环境中的 Python，无需激活脚本，也无需修改 PowerShell 执行策略。
依赖只安装到项目的 `.venv` 中，不修改系统 Python。

以后启动只需执行最后一条命令。请保持项目文件完整，窗口启动时需要读取 `clipnest/style.qss`。

## 使用方法

1. 启动后状态显示 **Listening（监听中）**，历史列表为空。
2. 在其他应用中复制文本，它会出现在列表顶部。
3. 选中一条记录，在右侧查看全文，点击 **Copy text（复制文本）** 重新使用。
4. 在左侧搜索框输入关键词，可以搜索完整文本。
5. 复制敏感内容前点击 **Pause（暂停）**，需要继续记录时点击 **Resume（恢复）**。
6. 点击 **Delete（删除）** 删除选中记录，或点击 **Clear all（清空全部）** 一键清空。

阅读某条历史时，新复制的内容不会抢走当前预览。
最小化窗口后仍会监听；关闭窗口会退出程序并丢弃历史记录，没有后台托盘进程或开机自启动。

## 隐私行为

- 历史内容仅在本地进程内存中保存，不写数据库、不写内容文件、不上传，没有统计追踪或云同步。
- 不把剪贴板文本写入应用调试日志。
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

普通测试使用离屏 Qt 窗口和隔离的模拟剪贴板，不读取或修改系统剪贴板。
真实 Windows 剪贴板测试默认跳过，需要单独启用。
实际验证结果与操作命令见 [测试记录](docs/TESTING.md)。

仓库包含 Windows + Python 3.13 的 GitHub Actions 测试配置。
提供配置不代表已经在远程 GitHub 上执行通过。

代码阅读顺序与关键知识说明见 [开发学习笔记](docs/DEVELOPMENT.zh-CN.md)。

## 项目结构

```text
ClipNest/
├── clipnest/
│   ├── __init__.py             # 版本号
│   ├── main.py                 # QApplication 与启动入口
│   ├── main_window.py          # 窗口、信号与剪贴板交互
│   ├── clipboard_history.py    # 纯 Python 历史规则
│   └── style.qss               # 浅色样式
├── tests/                     # 历史规则、界面、可选 Windows 集成测试
├── tools/capture_screenshot.py # 使用示例数据生成真实界面截图
├── docs/                      # 截图、测试记录、学习笔记
├── .github/workflows/tests.yml
├── requirements.txt
├── requirements-dev.txt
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

第一版没有使用 SQLite 或 Windows 原生剪贴板 API。

## 当前限制

- 暂无持久化、图片与文件历史、全局快捷键、托盘、安装包或云同步。
- 界面当前为英文，可以记录和展示中文等 Unicode 文本。
- 限制的是 100 条记录，不是总字节数；超大文本可能占用较多内存或影响显示速度。
- 监听依赖来源程序的剪贴板格式，以及 Qt/Windows 的通知；读取失败时会显示提示，并等待下一次变化。
- 目标平台为 Windows 11，尚未验证其他操作系统。

## 参与贡献

欢迎小范围修复和清晰的问题反馈。请提供 Windows、Python、PySide6 版本、复现步骤和人工示例文本。
不要提交真实密码或个人剪贴板内容。提交改动前请运行普通测试。

## 许可证

ClipNest 源代码使用 [MIT License](LICENSE)。PySide6 和 Qt 是独立依赖，分别遵守它们自己的许可证。
