using System.ComponentModel;
using System.Drawing;
using System.Text;
using System.Windows.Forms;

namespace CSharpCases.Viewer;

/// <summary>
/// 主窗口：左树选题目，右边上下分代码和输出。
///
/// 布局全部手写（不用设计器），因为这里只有四个控件，手写比 .Designer.cs 更好读。
/// 控件树：
///   SplitContainer(纵向)
///   ├─ 左：Panel[搜索框 + TreeView]
///   └─ 右：SplitContainer(横向)
///        ├─ 上：Panel[标题栏 + TabControl(Program.cs / Algorithms.cs)]
///        └─ 下：Panel[输出工具条 + RichTextBox]
/// </summary>
public sealed class MainForm : Form
{
    /// <summary>仓库根（含 Samples/ 的那一层）。LoadCatalog 之后才有效。</summary>
    private static string Root => CaseCatalog.RepoRoot;

    private readonly TextBox _search = new();
    private readonly TreeView _tree = new();
    private readonly Label _titleLabel = new();
    private readonly Label _metaLabel = new();
    private readonly Button _runButton = new();
    private readonly Button _stopButton = new();
    private readonly Button _openButton = new();
    private readonly TabControl _tabs = new();
    private readonly RichTextBox _algorithms = new();
    private readonly RichTextBox _program = new();
    private readonly RichTextBox _output = new();
    private readonly Label _status = new();

    private CaseEntry? _current;
    private CancellationTokenSource? _running;

    public MainForm(string? startNumber = null, bool autoRun = false)
    {
        Text = "C# 版 200 题 · 示例查看器";
        StartPosition = FormStartPosition.CenterScreen;
        MinimumSize = new Size(900, 600);
        Size = new Size(1280, 820);
        Font = new Font("Microsoft YaHei UI", 9F);
        BackColor = Color.FromArgb(0xF7, 0xF9, 0xFA);

        BuildLayout();
        LoadCatalog();

        if (startNumber is not null)
        {
            Shown += async (_, _) =>
            {
                if (SelectByNumber(startNumber) && autoRun)
                    await RunCurrentAsync();
            };
        }
    }

    /// <summary>按编号选中题目（"188" / "0188" 都行）。</summary>
    public bool SelectByNumber(string number)
    {
        var key = number.TrimStart('0');
        if (key.Length == 0) key = "0";
        var wanted = key.PadLeft(3, '0');

        foreach (TreeNode group in _tree.Nodes)
        {
            foreach (TreeNode child in group.Nodes)
            {
                if (child.Tag is not CaseEntry e || e.Number != wanted) continue;
                _tree.SelectedNode = child;
                child.EnsureVisible();
                return true;
            }
        }
        return false;
    }

    /// <summary>供外部（命令行 --run）触发一次运行。</summary>
    public Task RunSelectedAsync() => RunCurrentAsync();

    // ── 布局 ──────────────────────────────────────────────────
    private void BuildLayout()
    {
        // 左侧：搜索 + 树。用 TableLayoutPanel 明确两行，避免 Dock 顺序把树压到搜索框下面
        var leftPanel = new TableLayoutPanel
        {
            Dock = DockStyle.Fill,
            ColumnCount = 1,
            RowCount = 3,
            Padding = new Padding(10, 10, 8, 10),
            BackColor = Color.FromArgb(0xF7, 0xF9, 0xFA),
            Margin = new Padding(0),
        };
        leftPanel.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        leftPanel.RowStyles.Add(new RowStyle(SizeType.Absolute, 30));
        leftPanel.RowStyles.Add(new RowStyle(SizeType.Absolute, 8));
        leftPanel.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

        _search.Dock = DockStyle.Fill;
        _search.PlaceholderText = "搜索编号 / 标题 / 分类…";
        _search.Margin = new Padding(0);
        _search.TextChanged += (_, _) => FilterTree();

        _tree.Dock = DockStyle.Fill;
        _tree.BorderStyle = BorderStyle.FixedSingle;
        _tree.HideSelection = false;
        _tree.FullRowSelect = true;
        _tree.ShowLines = false;
        _tree.ItemHeight = 24;
        _tree.BackColor = Color.White;
        _tree.Margin = new Padding(0);
        _tree.AfterSelect += (_, e) => OnTreeSelect(e.Node);

        leftPanel.Controls.Add(_search, 0, 0);
        leftPanel.Controls.Add(_tree, 0, 2);

        // 右侧上方：标题条 + 代码页
        // 用 TableLayoutPanel 分两行（标题条定高 66、代码页占满），
        // 比两个 Dock 控件叠加更可靠——Dock 的叠放顺序很容易把标题压住。
        var rightTop = new TableLayoutPanel
        {
            Dock = DockStyle.Fill,
            ColumnCount = 1,
            RowCount = 2,
            Margin = new Padding(0),
            Padding = new Padding(0),
        };
        rightTop.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        rightTop.RowStyles.Add(new RowStyle(SizeType.Absolute, 66));
        rightTop.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

        var header = new Panel { Dock = DockStyle.Fill, Padding = new Padding(12, 9, 12, 6) };
        header.Paint += (_, e) => e.Graphics.DrawLine(
            Pens.Gainsboro, 0, header.Height - 1, header.Width, header.Height - 1);

        // 用 TableLayoutPanel 再分两行放标题和副标题，避免 Dock=Top 的高度累加算错
        var headText = new TableLayoutPanel
        {
            Dock = DockStyle.Fill,
            ColumnCount = 1,
            RowCount = 2,
            Margin = new Padding(0),
        };
        headText.RowStyles.Add(new RowStyle(SizeType.Absolute, 28));
        headText.RowStyles.Add(new RowStyle(SizeType.Absolute, 20));

        _titleLabel.Dock = DockStyle.Fill;
        _titleLabel.AutoSize = false;
        _titleLabel.TextAlign = ContentAlignment.MiddleLeft;
        _titleLabel.Font = new Font("Microsoft YaHei UI", 12F, FontStyle.Bold);
        _titleLabel.ForeColor = Color.FromArgb(0x22, 0x27, 0x2B);
        _titleLabel.Text = "从左侧选一道题";
        _titleLabel.Margin = new Padding(0);

        _metaLabel.Dock = DockStyle.Fill;
        _metaLabel.AutoSize = false;
        _metaLabel.TextAlign = ContentAlignment.MiddleLeft;
        _metaLabel.ForeColor = Color.FromArgb(0x6A, 0x73, 0x7D);
        _metaLabel.Text = "";
        _metaLabel.Margin = new Padding(0);

        headText.Controls.Add(_titleLabel, 0, 0);
        headText.Controls.Add(_metaLabel, 0, 1);
        header.Controls.Add(headText);

        rightTop.Controls.Add(header, 0, 0);

        _tabs.Dock = DockStyle.Fill;
        _tabs.Margin = new Padding(0);
        ConfigureCodeBox(_algorithms);
        ConfigureCodeBox(_program);

        var page1 = new TabPage("Algorithms.cs（讲解 + 算法）") { BackColor = Color.White, Padding = new Padding(2) };
        page1.Controls.Add(_algorithms);
        var page2 = new TabPage("Program.cs（入口）") { BackColor = Color.White, Padding = new Padding(2) };
        page2.Controls.Add(_program);
        _tabs.TabPages.Add(page1);
        _tabs.TabPages.Add(page2);
        rightTop.Controls.Add(_tabs, 0, 1);

        // 右侧下方：输出
        var rightBottom = new TableLayoutPanel
        {
            Dock = DockStyle.Fill,
            ColumnCount = 1,
            RowCount = 2,
            Margin = new Padding(0),
            Padding = new Padding(0),
        };
        rightBottom.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        rightBottom.RowStyles.Add(new RowStyle(SizeType.Absolute, 46));
        rightBottom.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

        var toolbar = new Panel { Dock = DockStyle.Fill, BackColor = Color.FromArgb(0xF2, 0xF5, 0xF7) };
        toolbar.Paint += (_, e) => e.Graphics.DrawLine(
            Pens.Gainsboro, 0, toolbar.Height - 1, toolbar.Width, toolbar.Height - 1);

        _runButton.Text = "▶  运行 (F5)";
        _runButton.Width = 106;
        _runButton.Height = 28;
        _runButton.Enabled = false;
        _runButton.BackColor = Color.FromArgb(0x3B, 0x5A, 0x6A);
        _runButton.ForeColor = Color.White;
        _runButton.FlatStyle = FlatStyle.Flat;
        _runButton.FlatAppearance.BorderSize = 0;
        _runButton.Margin = new Padding(0, 0, 8, 0);
        _runButton.Cursor = Cursors.Hand;
        _runButton.Click += async (_, _) => await RunCurrentAsync();

        _stopButton.Text = "■  停止";
        _stopButton.Width = 76;
        _stopButton.Height = 28;
        _stopButton.Enabled = false;
        _stopButton.FlatStyle = FlatStyle.Flat;
        _stopButton.Margin = new Padding(0);
        _stopButton.Cursor = Cursors.Hand;
        _stopButton.Click += (_, _) => _running?.Cancel();

        _openButton.Text = "在编辑器中打开  →";
        _openButton.Width = 140;
        _openButton.Height = 28;
        _openButton.FlatStyle = FlatStyle.Flat;
        _openButton.Enabled = false;
        _openButton.Cursor = Cursors.Hand;
        _openButton.Margin = new Padding(0);
        _openButton.Click += (_, _) => OpenInEditor();

        _status.Dock = DockStyle.Fill;
        _status.TextAlign = ContentAlignment.MiddleLeft;
        _status.ForeColor = Color.FromArgb(0x6A, 0x73, 0x7D);
        _status.Margin = new Padding(0);
        _status.Text = "";

        // 三段：左按钮组（定宽） / 状态文字（伸缩） / 右按钮（定宽）
        var bar = new TableLayoutPanel
        {
            Dock = DockStyle.Fill,
            ColumnCount = 3,
            RowCount = 1,
            Margin = new Padding(0),
            Padding = new Padding(12, 0, 12, 0),
        };
        bar.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 190));
        bar.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        bar.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 148));
        bar.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

        var btnGroup = new FlowLayoutPanel
        {
            Dock = DockStyle.Fill,
            Margin = new Padding(0),
            WrapContents = false,
            AutoSize = false,
        };
        btnGroup.Controls.Add(_runButton);
        btnGroup.Controls.Add(_stopButton);

        bar.Controls.Add(btnGroup, 0, 0);
        bar.Controls.Add(_status, 1, 0);
        bar.Controls.Add(_openButton, 2, 0);
        toolbar.Controls.Add(bar);

        _output.Dock = DockStyle.Fill;
        _output.ReadOnly = true;
        _output.BorderStyle = BorderStyle.None;
        _output.BackColor = Color.FromArgb(0x1E, 0x25, 0x28);
        _output.ForeColor = Color.FromArgb(0xE6, 0xED, 0xF3);
        _output.Font = new Font("Consolas", 10F);
        _output.WordWrap = false;
        _output.DetectUrls = false;
        _output.ScrollBars = RichTextBoxScrollBars.Both;
        _output.Text = "选一道题，然后按「运行」或 F5。\r\n首次运行要先编译，约 3~6 秒；之后再跑就快了。";

        rightBottom.Controls.Add(toolbar, 0, 0);
        rightBottom.Controls.Add(_output, 0, 1);

        // 右侧上下分割
        var rightSplit = new SplitContainer
        {
            Dock = DockStyle.Fill,
            Orientation = Orientation.Horizontal,
            SplitterWidth = 6,
            BackColor = Color.FromArgb(0xE2, 0xE7, 0xEB),
        };
        rightSplit.Panel1.Controls.Add(rightTop);
        rightSplit.Panel2.Controls.Add(rightBottom);

        // 整体左右分割
        var mainSplit = new SplitContainer
        {
            Dock = DockStyle.Fill,
            Orientation = Orientation.Vertical,
            SplitterWidth = 6,
            BackColor = Color.FromArgb(0xE2, 0xE7, 0xEB),
        };
        mainSplit.Panel1.Controls.Add(leftPanel);
        mainSplit.Panel2.Controls.Add(rightSplit);
        mainSplit.Panel1MinSize = 220;

        Controls.Add(mainSplit);

        // 分割条位置得等窗口显示后设，否则会被 25% 默认值覆盖
        Shown += (_, _) =>
        {
            mainSplit.SplitterDistance = 280;
            rightSplit.SplitterDistance = (int)(rightSplit.Height * 0.50);
            _search.Focus();
        };

        KeyPreview = true;
        KeyDown += async (_, e) =>
        {
            if (e.KeyCode == Keys.F5 && _runButton.Enabled) { await RunCurrentAsync(); e.Handled = true; }
        };
    }

    private static void ConfigureCodeBox(RichTextBox box)
    {
        box.Dock = DockStyle.Fill;
        box.ReadOnly = true;
        box.BorderStyle = BorderStyle.None;
        box.BackColor = Color.White;
        box.ForeColor = Color.FromArgb(0x22, 0x27, 0x2B);
        box.Font = new Font("Consolas", 10.5F);
        box.WordWrap = false;
        box.DetectUrls = false;
        box.ScrollBars = RichTextBoxScrollBars.Both;
        box.HideSelection = false;
    }

    // ── 数据 ──────────────────────────────────────────────────
    private void LoadCatalog()
    {
        var groups = CaseCatalog.Load();
        _tree.BeginUpdate();
        _tree.Nodes.Clear();
        foreach (var (category, items) in groups)
        {
            var node = new TreeNode($"{category}  ({items.Count})")
            {
                Tag = null,
                NodeFont = new Font("Microsoft YaHei UI", 9F, FontStyle.Bold),
            };
            foreach (var item in items)
            {
                node.Nodes.Add(new TreeNode($"{item.Number}  {item.Title}") { Tag = item });
            }
            _tree.Nodes.Add(node);
        }
        _tree.ExpandAll();
        _tree.EndUpdate();

        var total = groups.Sum(g => g.Items.Count);
        Text = $"C# 版 200 题 · 示例查看器  —  {total} 个可运行示例";
    }

    private void FilterTree()
    {
        var keyword = _search.Text;
        _tree.BeginUpdate();
        foreach (TreeNode group in _tree.Nodes)
        {
            var visible = 0;
            foreach (TreeNode child in group.Nodes)
            {
                var hit = child.Tag is CaseEntry e && e.Matches(keyword);
                child.ForeColor = hit ? Color.FromArgb(0x22, 0x27, 0x2B) : Color.FromArgb(0xB0, 0xB8, 0xBF);
                if (hit) visible++;
            }
            // 分组本身命中关键词（如「算法」）就整组亮起来
            var groupHit = group.Text.Contains(keyword, StringComparison.OrdinalIgnoreCase);
            if (groupHit && !string.IsNullOrWhiteSpace(keyword))
            {
                foreach (TreeNode child in group.Nodes) child.ForeColor = Color.FromArgb(0x22, 0x27, 0x2B);
                visible = group.Nodes.Count;
            }
            group.Expand();
        }
        _tree.EndUpdate();
    }

    private void OnTreeSelect(TreeNode? node)
    {
        if (node?.Tag is not CaseEntry entry) return;
        _current = entry;

        _titleLabel.Text = $"{entry.Number}  {entry.Title}";
        _metaLabel.Text = $"{entry.Category}    ·    {Path.GetRelativePath(Root, entry.Folder)}";

        LoadCode(_algorithms, entry.CodePath);
        LoadCode(_program, entry.ProgramPath);

        _runButton.Enabled = true;
        _openButton.Enabled = true;
        _status.Text = "点「运行」看输出（F5）";
        _output.Text = "";

        Text = $"{entry.Number} {entry.Title}  —  C# 版 200 题 · 示例查看器";
    }

    private void LoadCode(RichTextBox box, string path)
    {
        if (!File.Exists(path))
        {
            box.Text = $"(找不到文件：{path})";
            return;
        }

        var code = File.ReadAllText(path, Encoding.UTF8);
        code = code.Replace("\r\n", "\n").Replace("\n", "\r\n");   // RichTextBox 认 \r\n
        SyntaxHighlighter.Apply(box, code);
        box.Select(0, 0);
        box.ScrollToCaret();
    }

    // ── 运行 ──────────────────────────────────────────────────
    private async Task RunCurrentAsync()
    {
        if (_current is null || _running is not null) return;

        var entry = _current;
        _running = new CancellationTokenSource();

        _runButton.Enabled = false;
        _stopButton.Enabled = true;
        _status.ForeColor = Color.FromArgb(0x6A, 0x73, 0x7D);
        _status.Text = "编译并运行中…";
        _output.Text = "";
        _output.SelectionColor = _output.ForeColor;

        var started = DateTime.Now;
        var pending = new Queue<string>();

        // 输出是逐行回调的，但回调在后台线程；用 Invoke 塞到 UI 线程会拖慢每一行。
        // 折中：每行只入队，再靠一个 60ms 的 Timer 批量刷进 RichTextBox。
        void OnLine(string line)
        {
            lock (pending) pending.Enqueue(line);
        }

        using var timer = new System.Windows.Forms.Timer { Interval = 60 };
        timer.Tick += (_, _) =>
        {
            string[] batch;
            lock (pending)
            {
                if (pending.Count == 0) return;
                batch = pending.ToArray();
                pending.Clear();
            }
            AppendOutput(string.Join("\r\n", batch) + "\r\n");
        };
        timer.Start();

        RunResult result;
        try
        {
            result = await CaseRunner.RunAsync(entry, OnLine, _running.Token);
        }
        catch (Exception ex)
        {
            timer.Stop();
            _running.Dispose();
            _running = null;
            _runButton.Enabled = true;
            _stopButton.Enabled = false;
            _status.ForeColor = Color.Firebrick;
            _status.Text = "启动失败";
            AppendOutput($"[查看器] 启动 dotnet 失败：{ex.Message}\r\n");
            return;
        }

        timer.Stop();

        // 把 timer 还没来得及刷的尾巴补上
        lock (pending)
        {
            if (pending.Count > 0)
                AppendOutput(string.Join("\r\n", pending.ToArray()) + "\r\n");
            pending.Clear();
        }

        _running.Dispose();
        _running = null;
        _runButton.Enabled = true;
        _stopButton.Enabled = false;

        var ms = (int)result.Elapsed.TotalMilliseconds;
        if (result.TimedOut)
        {
            _status.ForeColor = Color.DarkOrange;
            _status.Text = $"超时（{ms} ms），已终止";
            AppendOutput($"\r\n── 超过 2 分钟未结束，已强制终止 ──\r\n");
        }
        else if (result.Ok)
        {
            _status.ForeColor = Color.FromArgb(0x1F, 0x7A, 0x4D);
            _status.Text = $"完成 · 退出码 0 · 耗时 {ms} ms";
            AppendOutput($"\r\n── 完成，耗时 {ms} ms ──\r\n");
        }
        else
        {
            _status.ForeColor = Color.Firebrick;
            _status.Text = $"失败 · 退出码 {result.ExitCode} · 耗时 {ms} ms";
            AppendOutput($"\r\n── 失败，退出码 {result.ExitCode} ──\r\n");
        }

        // 跑完滚回顶部：结果是给人从头读的，不是盯着尾巴猜
        _output.SelectionStart = 0;
        _output.ScrollToCaret();
    }

    private void AppendOutput(string text)
    {
        _output.AppendText(text);
        _output.SelectionStart = _output.TextLength;
        _output.ScrollToCaret();
    }

    private void OpenInEditor()
    {
        if (_current is null || !File.Exists(_current.CodePath)) return;
        try
        {
            System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
            {
                FileName = _current.CodePath,
                UseShellExecute = true,
            });
        }
        catch (Exception ex)
        {
            MessageBox.Show(this, $"打不开文件：{ex.Message}", "提示",
                MessageBoxButtons.OK, MessageBoxIcon.Warning);
        }
    }
}
