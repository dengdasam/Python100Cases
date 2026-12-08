using CSharpCases.Core;
using Xunit;

namespace CSharpCases.Tests;

/// <summary>
/// 反射驱动：为每个题目类自动生成一条测试，新增题目不用改本文件。
/// 这里只做「通用体检」——能跑、不抛异常、有输出、编号不重。
/// 具体业务断言的测试写在 CaseAssertions.cs 里。
/// </summary>
public sealed class SmokeTests
{
    public static TheoryData<string> AllCaseNumbers()
    {
        var data = new TheoryData<string>();
        foreach (var c in CaseRunner.All) data.Add(c.Number);
        return data;
    }

    [Fact]
    public void 题目发现数量不少于_1()
    {
        Assert.NotEmpty(CaseRunner.All);
    }

    [Fact]
    public void 编号唯一且格式为三位数字()
    {
        var numbers = CaseRunner.All.Select(c => c.Number).ToList();
        Assert.Equal(numbers.Count, numbers.Distinct().Count());
        Assert.All(numbers, n => Assert.Matches(@"^\d{3}$", n));
    }

    [Theory]
    [MemberData(nameof(AllCaseNumbers))]
    public void 每题都能运行且不抛异常(string number)
    {
        var info = CaseRunner.Find(number);
        Assert.NotNull(info);

        var (ok, output, elapsed, error) = CaseRunner.RunOne(info!);
        Assert.True(ok, $"[{number}] 抛异常: {error?.GetType().Name}: {error?.Message}");
        Assert.False(string.IsNullOrWhiteSpace(output), $"[{number}] 输出为空");
        Assert.True(elapsed < TimeSpan.FromSeconds(20), $"[{number}] 耗时 {elapsed.TotalSeconds:F1}s，疑似死循环");
    }
}
