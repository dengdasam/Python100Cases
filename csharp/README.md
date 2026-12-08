# C# 版 100 题示例（对齐 Python100Cases）

参考 [Python100Cases](https://github.com/dengdasam/Python100Cases) 重写的 C# 版本。
目标不是逐行直译，而是**用 C# 的方式重新讲一遍同样的知识点**，并补上 C# 特有的坑。

> 当前进度：**前 100 题已完成**（101~200 待续）。

## 环境要求

| 项目 | 要求 |
|:--|:--|
| 操作系统 | **仅 Windows**（含 6 道 WinForms 图形题，全仓统一 Windows 专属） |
| SDK | .NET 10 SDK（LTS，支持至 2028-11） |
| 目标框架 | `net10.0-windows` |

Linux / macOS 无法编译本项目：`TargetFramework=net10.0-windows` + `UseWindowsForms=true`
在非 Windows 上会直接报 `NETSDK1100`。这是有意取舍——见文末「设计决策」。

## 快速开始

```bash
# 列出全部题目
dotnet run --project src/CSharpCases -- list

# 运行第 1 题
dotnet run --project src/CSharpCases -- 1

# 依次运行全部题目，只报告失败
dotnet run --project src/CSharpCases -- check

# 打开图形题窗体（056 / 057 / 058 / 059（含 065）/ 063（含 064））
dotnet run --project src/CSharpCases.WinForms -- 056

# 跑测试
dotnet test
```

## 项目结构

```
CSharpCases/
├── CSharpCases.slnx
├── src/
│   ├── CSharpCases/                   # 控制台题解（89 个文件覆盖 95 个编号）
│   │   ├── Program.cs                 # 入口：list / all / check / 编号
│   │   ├── Cases/Case001.cs … Case100.cs
│   │   └── Core/
│   │       ├── CaseContract.cs        # 题目「约定」：静态 Number/Title/Run
│   │       └── CaseRunner.cs          # 反射自动发现 + 分发
│   └── CSharpCases.WinForms/          # 图形题（5 个窗体覆盖 6 个编号）
│       ├── Drawing/Shapes.cs          # 纯绘制逻辑，可被测试直接调用
│       └── Forms/Case056Form.cs …     # 窗体只是薄壳
└── tests/
    ├── CSharpCases.Tests/             # xUnit v3：269 个测试
    └── CSharpCases.WinForms.Tests/    # xUnit v3：10 个像素/几何断言
```

## 编号 → 文件 映射说明

100 个编号对应 **89 个控制台文件 + 5 个窗体**，差额来自「合并题」：

| 编号 | 处理方式 |
|:--|:--|
| 042 | 含原题 043「作用域、类的方法与变量」 |
| 054 | 含原题 055「按位取反」 |
| 060 | 含原题 070「字符串长度II」 |
| 084 | 含原题 086「连接字符串II」 |
| 005 | 含原题 066「三数排序」（另设 Case066 讲比较交换法） |
| 059 | WinForms 窗体同时演示原题 065「画组合图形」 |
| 063 | WinForms 窗体同时演示原题 064「画椭圆、矩形」 |

## 设计决策

### 1. 为什么全仓 Windows 专属

原 Python 版的 056~059/063~065 是 tkinter 图形题。可选方案有两个：

- **字符画替代**（Bresenham 手写画线画圆）：保持跨平台，但丢掉「真 GUI」的教学价值
- **WinForms 真窗体**：保留图形绘制教学点，代价是全仓不能跨平台

选了后者。理由：这 6 道题的原始目的就是让学生看到「窗口里画出来的东西」，
用字符画替代等于换了一道题。Windows 在 C# 学习场景里占绝对多数，门槛可以接受。

### 2. 为什么不用接口约束题目

C# 不允许静态类实现接口（`CS0714`）。所以改用「约定 + 反射」：

```csharp
public static class Case001
{
    public static string Number => "001";
    public static string Title => "数字组合";
    public static string Run() => "…";
}
```

`CaseRunner` 反射扫描所有 `Case*` 静态类，按属性/方法名发现。
新增题目只需加一个文件，`CaseRunner`、`Program`、测试代码都不动。

### 3. 为什么图形逻辑放在 Shapes 而不是窗体里

```csharp
// Drawing/Shapes.cs —— 纯函数，只依赖 Graphics
public static void Circle(Graphics g, Size canvas) { … }

// Forms/Case056Form.cs —— 薄壳，一行转发
protected override void OnPaint(PaintEventArgs e) => Shapes.Circle(e.Graphics, ClientSize);
```

这样测试可以 `new Bitmap(400, 320)` → `Graphics.FromImage` → 调 `Shapes.Circle` → 逐像素断言，
**不需要真的开窗口**。窗体本身只做 `DrawToBitmap` 冒烟测试（不比对像素，字体和 DPI 会漂）。

### 4. 测试为什么不断言像素总数

抗锯齿算法与 GDI+ 版本会让「非白像素个数」在同一份代码上漂移。
所以 `ShapesTests` 用的是**结构性断言**：

- 画圆：四个极值点必有墨、四角必是背景色、圆内某点必是背景
- 画线：两端点命中、相邻点 8-连通（Bresenham 正确性）
- 画矩形：描边矩形内部为空、填充矩形内部有色

这类断言跨机器稳定，`-c Release` / Debug 都一样。

## 与 Python 版的差异

| 维度 | Python 版 | C# 版 |
|:--|:--|:--|
| 测试方式 | 输出文本快照 + 三层归一化（掩码/白名单/正则） | **直接断言具体值**（`Assert.Equal(1534, …)`），不用快照 |
| GUI 题 | tkinter 窗口 | WinForms 窗体 + 像素断言 |
| 平台 | 跨平台 | Windows 专属 |
| 金额 | float | `decimal`（并说明原因） |
| 随机/耗时类题 | 掩码处理输出 | 断言不变量（区间、去重后相等），不比具体值 |

## 测试覆盖

```
dotnet test
# CSharpCases.Tests:           269 passed
# CSharpCases.WinForms.Tests:   10 passed
```

`CSharpCases.Tests` 分两层：

- `SmokeTests`：反射枚举全部题目，逐个验证「能跑、不抛异常、有输出、20 秒内完成、编号不重复」
- `CaseAssertions`：对确定性题目断言业务结果（如 `Case021_十天猴子共1534个桃`）

`CaseAssertions` 通过 `InternalsVisibleTo` 直接调用各题的 `internal` 辅助方法，
所以断言的是**算法本身**，不是它打印出来的字符串——改输出措辞不会让测试误红。

## 已知取舍

- **耗时类题的数字会变**：`Case077`、`Case084` 打印 `Stopwatch` 实测值，不同机器读数不同。
  这些题不做具体值断言，只断言「四种方式结果一致」这类不变量。
- **区域相关题**：`Case079`（字符串排序）会打印 `StringComparer.InvariantCulture` 的结果，
  在 ICU 数据不完整的系统上可能与预期不同，但不影响测试通过。
- **101~200 题未写**：现代 C# 特性、算法数据结构、实用工具、.NET 标准库专题，
  计划按原大纲继续补齐。

## 继续往下写

新增一道题：

1. 在 `src/CSharpCases/Cases/` 下建 `CaseNNN.cs`
2. 写 `public static class CaseNNN`，带 `Number` / `Title` / `Run()`
3. `dotnet run --project src/CSharpCases -- NNN` 即可跑，`dotnet test` 自动纳入体检

不用改任何注册代码或测试文件。
