# 从代码理解 ClipNest

先按 README 启动程序，用人工文本完成一次复制、搜索、重新复制和删除，再阅读代码。

## 建议阅读顺序

1. `clipnest/clipboard_history.py`：普通 Python 对象怎样保存数据。
2. `tests/test_clipboard_history.py`：怎样把需求变成可以运行的断言。
3. `clipnest/main.py`：GUI 程序的入口与事件循环。
4. `clipnest/main_window.py`：信号怎样连接到历史模块和界面。
5. `tests/test_main_window.py`：怎样测试真正的按钮，同时隔离系统剪贴板。
6. `clipnest/system_tray.py`：托盘菜单如何复用窗口的暂停、恢复与退出操作。
7. `clipnest/single_instance.py`：两个进程如何避免重复监听，并通知已有窗口重新显示。
8. `clipnest/global_shortcut.py` 与 `clipnest/shortcut_dialog.py` 处理快捷键注册、冲突和设置。
9. `clipnest/quick_panel.py` 与 `clipnest/clip_list.py` 展示同一份记录，并处理键盘和鼠标操作。

## 一个复制动作发生后

```mermaid
flowchart LR
    A[其他应用复制文本] --> B[QClipboard.dataChanged]
    B --> C{暂停或不支持的格式?}
    C -->|是| D[忽略]
    C -->|否| E[ClipboardHistory.add]
    E --> F{非空且不连续重复?}
    F -->|是| G[插入顶部并保留最近 100 条]
    G --> H[刷新列表和预览]
    F -->|否| D
```

`dataChanged.connect(self._on_clipboard_changed)` 表示：Qt 收到剪贴板变化时，调用这个方法。
这是“信号与槽”的基本用法，所以不需要写一个不停检查剪贴板的循环。

`app.exec()` 启动 Qt 的事件循环，持续处理复制通知、按钮点击和窗口重绘。

## 历史数据为什么单独放一个文件

`ClipboardEntry` 使用 `@dataclass(frozen=True)`，用很少的代码表达一条不可随意修改的记录：
ID、原始文本、复制时间。

`ClipboardHistory` 管理一个普通列表。新记录放在第 0 个位置；超出 100 条后切掉末尾。
它不知道窗口是什么，也不接触系统剪贴板，因此大部分规则可以直接用 pytest 验证。

摘要只用于列表展示。原始文本始终保存在 `entry.text` 中，复制按钮也使用原文。

## 为什么删除用 ID

搜索后，界面中的“第 1 条”可能是原始历史里的第 20 条。
如果按列表位置删除，就可能删错。

每条记录有不重复的 ID；界面把它放在列表项的 `UserRole` 数据中。
删除时取出 ID，再让历史模块查找对应记录。

## 为什么重新复制不重复入库

写入剪贴板也会触发 `dataChanged`。直接重新保存会把自己的复制再记录一次。

因此复制按钮写入纯文本时，还写入一个小的内部 MIME 标记。
监听函数看到该标记就跳过。这个标记也能处理稍晚到达的重复通知。

## 为什么测试不直接使用系统剪贴板

普通测试通过构造参数传入 `FakeClipboard`。它提供窗口用到的几个方法和同名信号，
可以模拟复制、读取失败和写入失败，同时不会碰用户正在使用的剪贴板。

另有一个需要主动启用的 Windows 集成测试，由独立进程执行复制，验证真实的系统通知。
测试只使用合成文本，原内容只在内存备份后恢复。

## 目录比最初建议多出的内容

- `style.qss`：把颜色和间距从窗口逻辑中分开，便于调整外观。
- `requirements-dev.txt`：运行软件只需 PySide6，写测试时才安装 pytest。
- 界面与集成测试文件：分别验证交互和真实剪贴板通知。
- `tools/capture_screenshot.py`：从真实窗口生成可重现的示例截图。
- `.github/workflows/tests.yml`：未来推送到 GitHub 后自动运行隔离测试。

没有引入数据库、Web 服务、复杂分层或额外 GUI 框架。

## v0.2：隐藏与退出的区别

`hide()` 只让窗口不可见，Qt 的事件循环和 `dataChanged` 连接仍在工作。
托盘可用时，`closeEvent()` 忽略关闭事件并隐藏窗口；不调用清理方法。
只有明确退出或托盘不可用时，才执行 `cleanup()`，断开剪贴板信号、停止定时器、丢弃历史。
清理方法可以重复调用，所以正常退出与 `finally` 收尾不会互相冲突。

窗口按钮和托盘菜单都调用 `set_paused()`，再通过 `listening_changed` 信号同步状态。
这样不会出现窗口显示“暂停”，但托盘仍显示“监听中”的两份状态。

`QLockFile` 负责“只能有一个实例”，`QLocalServer/QLocalSocket` 只负责“请显示已有窗口”。
Windows 的本地管道本身不能保证只有一个服务器，所以不能只靠管道判断是否重复运行。
这些 Qt 类已经随 PySide6 提供，不需要新增第三方运行依赖。锁文件不保存剪贴板内容。

新增文件按职责分开：托盘、单实例和打包脚本各自很小，原来的历史模型保持不变。

## v0.3 开发预览版的快捷面板

试着在托盘运行时按一次 Ctrl+Alt+V，输入关键字，再按 ↓ 和 Enter。

```mermaid
flowchart LR
    A[Windows 发送 WM_HOTKEY] --> B[MainWindow.nativeEvent]
    B --> C[打开或收起 QuickPanel]
    C --> D[按关键词查找历史]
    D --> E[选中记录的稳定 ID]
    E --> F[MainWindow.copy_entry]
    F -->|写入成功| G[收起并尝试恢复焦点]
    F -->|写入失败| H[保留搜索词和选中项]
```

主窗口通过单实例检查后，才会调用 Windows 的
[RegisterHotKey](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-registerhotkey)
注册一个组合键。窗口隐藏时仍然存在，因此还可以接收
[WM_HOTKEY](https://learn.microsoft.com/en-us/windows/win32/inputdev/wm-hotkey)。
Qt 在 `nativeEvent` 中转交这条消息，程序核对窗口和注册编号后再打开面板。
这里使用 Python 标准库 `ctypes`，无需额外的键盘监听库。

改键时先用另一个编号申请新组合。Windows 拒绝时，原组合仍能用。保存设置成功后才释放旧编号。
禁用或退出时会注销当前快捷键。只有改键或禁用的偏好写入本地设置文件。

两个窗口共用 `ClipboardHistory` 和复制操作，分别维护自己的搜索词和选中项。
小窗只拿稳定 ID 去查原文，能避免复制到截断的摘要，也不会改变主窗口正在预览的内容。
收起时清空小窗的搜索词和列表。复制后，若小窗仍持有前台焦点，程序会尝试把焦点交还原窗口。
[Windows 可能限制切换前台窗口](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setforegroundwindow)，
因此仍由用户在目标程序中按 Ctrl+V。

## Git 流程

提交前可以先使用 `git status` 查看文件，再使用 `git diff --cached` 检查暂存内容。

首次提交需要 Git 作者姓名和邮箱。
可以只为这个仓库配置自己的显示名称和 GitHub 提供的 noreply 邮箱，避免影响其他项目。
确认暂存内容后再进行本地提交；远程仓库和公开发布是后续独立步骤。
