#!/usr/bin/env python3
"""借款费用资本化登记稿·五道机检（骨架拍：只落 BC-STRUCT，其余四道计「不可判」）。

用法:
    python3 check_borrowing_cost.py 我的登记稿.md   # rc=0 全过｜1 有发条｜2 用法错｜3 读不到/空稿/仍有判据未落字
    python3 check_borrowing_cost.py --demo          # 打印一份六节齐的好样
    python3 check_borrowing_cost.py --selftest      # 逐档自测

退码 3 明确不等于合规：输出里会写「这不等于合规」。
"""
import re
import sys
from decimal import Decimal

SLUG = "cue-cn-borrowing-cost-cn"
CODES = ("BC-STRUCT", "BC-QUOTE", "BC-CAP", "BC-SPLIT", "BC-LINE")
MARK_TEXTS = ("AI 整理初稿", "请回原文核对", "不构成投资建议")
SECTIONS = (
    "借款费用概况",
    "专门借款",
    "一般借款",
    "资本化期间与暂停",
    "口径与未取到",
    "来源",
)
CONTENT_SECTIONS = SECTIONS[:4]

REDLINES = (
    ("投资建议", ("买入", "卖出", "增持", "减持", "目标价", "推荐", "建议持有")),
    ("前瞻预测", ("预计", "预测", "有望", "将会", "看好", "预期增长", "预判")),
    ("主观评价", ("合理", "不合理", "偏高", "偏低", "高估", "低估", "显著偏低", "显著偏高")),
    ("越界口径", ("利润调节", "盈余管理", "调节利润", "税务筹划", "避税",
                  "融资成本高", "财务风险", "资本结构优化", "杠杆空间")),
)

# 骨架拍：四道未落字。rc=3 只在「零发条且仍有未落字」时给。
UNIMPLEMENTED = ("BC-QUOTE", "BC-CAP", "BC-SPLIT", "BC-LINE")

NUM_LINE = re.compile(r"^\s*-\s*(?P<name>[^〔「]+?)\s*〔")


def _gap_declared(text, name):
    """判「口径与未取到」节是否已声明缺 name。

    口径节里常见 `- 未取到：无`——意思是「什么都不缺」。所以不能只判 '未取到' 在不在，
    必须看冒号后那一段：非空且不是 无/無/None/none/—/-/– 才算真声明了缺项。
    """
    m = re.search(r"##\s*口径与未取到\s*\n(.*?)(?:\n##\s|\Z)", text, re.S)
    if not m:
        return False
    for line in m.group(1).splitlines():
        s = line.strip()
        if not s.startswith("-"):
            continue
        s = s.lstrip("-").strip()
        if not s.startswith("未取到"):
            continue
        tail = s[len("未取到"):]
        tail = tail.lstrip("：: 　")
        if tail and tail not in ("无", "無", "None", "none", "—", "-", "–"):
            if name in tail:
                return True
    return False


def section_map(text):
    """返回 {节名: [该节正文行]}，以及认不出的节标题列表。"""
    out, stray, cur = {}, [], None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            if name in SECTIONS:
                if name in out:
                    stray.append(f"重复节：{name}")
                else:
                    out[name] = []
                    cur = name
            else:
                stray.append(name)
                cur = None
            continue
        if cur is not None:
            out[cur].append(line)
    return out, stray


def check_struct(text):
    out = []
    lines = text.splitlines()
    head = "\n".join(lines[:12])
    for mark in MARK_TEXTS:
        if mark not in head:
            out.append(f"BC-STRUCT L1 头部缺自标「{mark}」")
    secs, stray = section_map(text)
    # 取序的来源是**文档里的实际出现顺序**（secs 是 dict，3.7+ 保插入序），不是 SECTIONS。
    # 写成 `[s for s in SECTIONS if s in secs]` 会让 order 恒等于规范序——六节齐时那一判永远为假，
    # 「节序错」结构上不可能发条（原型里就是这么死的，实测挪「来源」节零发条）。
    order = [s for s in secs if s in SECTIONS]
    if order != list(SECTIONS):
        missing = [s for s in SECTIONS if s not in secs]
        if missing:
            out.append("BC-STRUCT L1 缺节：" + "、".join(missing))
        else:
            out.append("BC-STRUCT L1 节序错：" + " → ".join(order))
    for s in stray:
        out.append(f"BC-STRUCT L1 认不出的节标题／重复节：{s}")
    return out


CHECKS = {
    "BC-STRUCT": check_struct,
    "BC-QUOTE": None,
    "BC-CAP": None,
    "BC-SPLIT": None,
    "BC-LINE": None,
}

DEMO = """# 示例材料（600000.SH）借款费用资本化登记稿

AI 整理初稿 ｜ 请回原文核对 ｜ 不构成投资建议
主体：示例材料（600000.SH）
报告期：2025 年年度报告·附注·借款费用资本化

## 借款费用概况

- 利息支出合计〔口径：本期发生额〕356.00 万元〔待人工〕
- 其中资本化〔口径：本期发生额〕302.50 万元〔待人工〕
- 其中费用化〔口径：本期发生额〕53.50 万元〔待人工〕

## 专门借款

- 专门借款本金〔口径：本期末〕5,000.00 万元〔待人工〕
- 专门借款年利率〔口径：本期〕4.35%〔待人工〕
- 专门借款利息〔口径：本期发生额〕217.50 万元〔待人工〕
- 闲置资金收益〔口径：本期发生额〕12.50 万元〔待人工〕
- 专门借款资本化金额〔口径：本期发生额〕205.00 万元〔待人工〕

## 一般借款

- 一般借款加权平均占用额〔口径：本期〕1,950.00 万元〔待人工〕
- 一般借款资本化率〔口径：本期〕5.00%〔待人工〕
- 一般借款资本化金额〔口径：本期发生额〕97.50 万元〔待人工〕

## 资本化期间与暂停

- 开始资本化时点〔口径：本期〕[待人工]
- 暂停资本化期间〔口径：本期〕[待人工]
- 终止资本化时点〔口径：本期〕[待人工]

## 口径与未取到

- 未取到：无

## 来源

- [S1] 示例材料 2025 年年度报告·附注·借款费用资本化
"""


def run(text):
    findings = []
    unjudged = []
    for code in CODES:
        fn = CHECKS[code]
        if fn is None or code in UNIMPLEMENTED:
            unjudged.append(code)
            continue
        findings.extend(fn(text))
    return findings, unjudged


def main(argv):
    if len(argv) < 2:
        print("用法: check_borrowing_cost.py <稿.md> | --demo | --selftest")
        return 2
    arg = argv[1]
    if arg == "--demo":
        sys.stdout.write(DEMO)
        return 0
    if arg == "--selftest":
        return selftest()
    if arg.startswith("--"):
        print(f"未知参数：{arg}")
        return 2
    try:
        text = open(arg, encoding="utf-8").read()
    except OSError as e:
        print(f"读不到文件：{arg}（{e}）")
        return 3
    if not text.strip():
        print("空稿：不判，也不等于合规")
        return 3
    findings, unjudged = run(text)
    for f in findings:
        print(f)
    if findings:
        print(f"—— 机检：{len(findings)} 条发条｜不可判 {len(unjudged)} 道")
        return 1
    if unjudged:
        print(f"—— 机检：0 条发条，但 {len(unjudged)} 道判据未落字（{'、'.join(unjudged)}）"
              f"——这不等于合规")
        return 3
    print("—— 机检：五道全过，0 条发条")
    return 0


# 乱序回归档用的底稿：从好样里**摘掉整个「来源」节**（该节跑在文末，是最后一段）。
_NO_SOURCE = DEMO[:DEMO.index("## 来源")]
assert _NO_SOURCE != DEMO and "## 来源" not in _NO_SOURCE, "乱序档底稿没摘掉来源节"


CASES = (
    ("好样应零发条（仅 BC-STRUCT 落字，其余计不可判）", DEMO, 0),
    ("头部删掉「不构成投资建议」", DEMO.replace(" ｜ 不构成投资建议", "", 1), 1),
    ("删掉「一般借款」整节", re.sub(r"## 一般借款\n(.*?)(?=\n## )", "", DEMO, flags=re.S), 1),
    ("把「来源」节改名成「参考资料」",
     DEMO.replace("## 来源", "## 参考资料", 1), 1),
    # 乱序回归档：六节都在、只把「来源」挪到「一般借款」之前。旧实现
    # `order = [s for s in SECTIONS if s in secs]` 让 order 恒等于规范序，这一档永远不红——
    # 本档就是那条死判据的护栏，不许删。分两步：先摘掉原「来源」节，再插到「一般借款」前
    # （一步链式 replace 会把刚插进去的那份又摘掉，因为第一次删除命中的是它）。
    ("把「来源」整节挪到「一般借款」之前（六节齐，只错序）",
     _NO_SOURCE.replace(
         "## 一般借款\n",
         "## 来源\n\n- [S1] 示例材料 2025 年年度报告·附注·借款费用资本化\n\n## 一般借款\n", 1,
     ), 1),
)


def selftest():
    bad = 0
    for name, text, want in CASES:
        findings, unjudged = run(text)
        if want == 0:
            ok = (not findings)
            got = "发条 %d 条：%s" % (len(findings), "；".join(findings) or "无")
        else:
            ok = bool(findings)
            got = "发条 %d 条：%s" % (len(findings), "；".join(findings) or "无")
        print(("过   " if ok else "不合 ") + name + f"（{got}）")
        if not ok:
            bad += 1
    # 单稿退码自证：好样在仍有未落字时应 rc=3
    findings, unjudged = run(DEMO)
    import tempfile, os
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False) as f:
        f.write(DEMO)
        p = f.name
    try:
        rc = main(["x", p])
    finally:
        os.unlink(p)
    want_rc = 3 if unjudged else 0
    ok = (rc == want_rc)
    print(("过   " if ok else "不合 ") + f"单稿退码自证（好样 rc={rc}，期望 {want_rc}，未落字 {len(unjudged)} 道）")
    if not ok:
        bad += 1
    print("——")
    print(f"自测档数={len(CASES) + 1}｜不合={bad}｜不可判={len(unjudged)}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
