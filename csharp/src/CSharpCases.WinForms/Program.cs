using CSharpCases.WinForms.Forms;

namespace CSharpCases.WinForms;

/// <summary>
/// WinForms 版入口：命令行参数选窗体。
///   dotnet run -- 056       打开第 056 题的窗体
///   dotnet run -- list      列出全部图形题
///   dotnet run              显示帮助
/// </summary>
public static class Program
{
    private static readonly (string Number, string Title, Func<Form> Factory)[] Forms =
    [
        ("056", "画圈",            () => new Case056Form()),
        ("057", "画线",            () => new Case057Form()),
        ("058", "画矩形",          () => new Case058Form()),
        ("059", "画图（丑）/065",  () => new Case059Form()),
        ("063", "画椭圆 /064",     () => new Case063Form()),
    ];

    [STAThread]
    public static void Main(string[] args)
    {
        ApplicationConfiguration.Initialize();

        if (args.Length == 0 || args[0] is "-h" or "--help")
        {
            Console.WriteLine("C# 版图形题（WinForms）");
            Console.WriteLine();
            Console.WriteLine("  dotnet run -- list       列出全部图形题");
            Console.WriteLine("  dotnet run -- 056        打开第 056 题");
            Console.WriteLine();
            Console.WriteLine("注意：需要 Windows + .NET 10 SDK。");
            return;
        }

        if (args[0] == "list")
        {
            foreach (var (number, title, _) in Forms) Console.WriteLine($"{number}  {title}");
            return;
        }

        var key = args[0].TrimStart('0').PadLeft(3, '0');
        var match = Forms.FirstOrDefault(f => f.Number == key);
        if (match.Factory is null)
        {
            Console.Error.WriteLine($"找不到第 {args[0]} 题的窗体。用 -- list 查看编号。");
            return;
        }

        Application.Run(match.Factory());
    }
}
