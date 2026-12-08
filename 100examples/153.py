# 题目：文本统计与词频分析
# 中文和英文的分词方式完全不同：
#   - 英文按空白切词，再做小写化、去标点
#   - 中文没有空格，只能按字统计，或用 jieba 之类做分词
# 这里不依赖任何第三方库，用正则处理标点，用字符类区分中英文。

import re
from collections import Counter

SAMPLE = '''Python is a programming language. Python is easy to learn,
and Python is powerful. 很多人用 Python 做数据分析。
数据分析需要 pandas，也可以用标准库 csv。
学习 Python 的关键是多写代码，多写代码才能熟练。'''

# 中文标点 + 英文标点的统一表
PUNCT = set('.,;:!?()[]{}"\'`~@#$%^&*-_=+|\\/<>，。；：！？（）【】《》“”‘’、—…·')


def clean_words(text, min_len=1):
    """英文词：转小写，去掉首尾标点，只保留字母数字和连字符。"""
    text = text.lower()
    # [a-z0-9-]+ 抓英文词，允许连字符（如 state-of-the-art）
    words = re.findall(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", text)
    return [w for w in words if len(w) >= min_len]


def chinese_chars(text):
    """只取汉字，按单字统计。"""
    return re.findall(r'[\u4e00-\u9fff]', text)


def chinese_bigrams(text):
    """中文按「相邻两字」切，比单字更有意义（类似简易分词）。"""
    chars = chinese_chars(text)
    return [chars[i] + chars[i + 1] for i in range(len(chars) - 1)]


def word_freq(text, top=None):
    """统一返回 [(词, 次数)] 列表，便于直接遍历。"""
    pairs = Counter(clean_words(text)).most_common()
    return pairs[:top] if top else pairs


def text_stats(text):
    lines = text.splitlines()
    en_words = clean_words(text)
    cn_chars = chinese_chars(text)
    return {
        '总字符数': len(text),
        '行数': len(lines),
        '非空行数': sum(1 for ln in lines if ln.strip()),
        '英文词数': len(en_words),
        '不同英文词': len(set(en_words)),
        '汉字数': len(cn_chars),
        '不同汉字': len(set(cn_chars)),
        '句子数': len([s for s in re.split(r'[.。!！?？]', text) if s.strip()]),
        '标点数': sum(1 for ch in text if ch in PUNCT),
    }


def longest_words(text, n=3):
    words = set(clean_words(text))
    return sorted(words, key=lambda w: (-len(w), w))[:n]


def stopword_demo(text, stop=None):
    """去掉停用词后的词频，这才是「关键词」该有的样子。"""
    stop = stop or {'is', 'a', 'to', 'and', 'the', 'of', 'in', 'it', 'for', 'can', 'be'}
    words = [w for w in clean_words(text) if w not in stop]
    return Counter(words).most_common()


def bigram_analysis(text):
    """英文相邻词组：找出常见的两词搭配。"""
    words = clean_words(text)
    pairs = [f'{words[i]} {words[i + 1]}' for i in range(len(words) - 1)]
    return Counter(pairs).most_common(5)


if __name__ == '__main__':
    print('=== 原始文本 ===')
    for i, line in enumerate(SAMPLE.splitlines(), 1):
        print(f'  {i}. {line}')
    print()

    print('=== 基础统计 ===')
    for k, v in text_stats(SAMPLE).items():
        print(f'  {k:10}: {v}')
    print()

    print('=== 英文词频 ===')
    for w, n in word_freq(SAMPLE):
        print(f'  {w:12} {n}')
    print()

    print('=== 去掉停用词后的关键词 ===')
    for w, n in stopword_demo(SAMPLE):
        print(f'  {w:12} {n}')
    print()

    print('=== 中文单字频次 (Top 10) ===')
    for ch, n in Counter(chinese_chars(SAMPLE)).most_common(10):
        print(f'  {ch} {"█" * n} {n}')
    print()

    print('=== 中文双字组合 (Top 8，比单字更有语义) ===')
    for bg, n in Counter(chinese_bigrams(SAMPLE)).most_common(8):
        print(f'  {bg:6} {n}')
    print()

    print('=== 最长英文词 ===')
    print(' ', longest_words(SAMPLE, 5))
    print()

    print('=== 英文词搭配 (Top 5) ===')
    for pair, n in bigram_analysis(SAMPLE):
        print(f'  {pair:24} {n}')
    print()

    print('=== 边界情况 ===')
    for t in ['', '   ', '...', 'a', '中文', 'a-b c_d']:
        print(f'  {t!r:10} -> 英文词 {clean_words(t)}，汉字 {chinese_chars(t)}')
