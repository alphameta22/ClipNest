# 从代码理解 ClipNest

先按 README 启动程序，用人工文本完成一次复制、搜索、重新复制和删除，再阅读代码。

## 建议阅读顺序

1. `clipnest/clipboard_history.py`：普通 Python 对象怎样保存数据。
2. `tests/test_clipboard_history.py`：怎样把需求变成可以运行的断言。
3. `clipnest/main.py`：GUI 程序的入口与事件循环。
4. `clipnest/main_window.py`：信号怎样连接到历史模块和界面。
5. `tests/test_main_window.py`：怎样测试真正的按钮，同时隔离系统剪贴板。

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

## Git 流程

提交前可以先使用 `git status` 查看文件，再使用 `git diff --cached` 检查暂存内容。

首次提交需要 Git 作者姓名和邮箱。
可以只为这个仓库配置自己的显示名称和 GitHub 提供的 noreply 邮箱，避免影响其他项目。
确认暂存内容后再进行本地提交；远程仓库和公开发布是后续独立步骤。
