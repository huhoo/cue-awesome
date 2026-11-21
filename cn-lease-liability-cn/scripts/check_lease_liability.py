#!/usr/bin/env python3
"""租赁负债与使用权资产登记稿·五道机检（骨架拍：LL-STRUCT 已落字，其余四道计「不可判」）。

用法:
    python3 check_lease_liability.py 我的租赁稿.md   # rc=0 全过｜1 有发条｜2 用法错｜3 读不到/空稿/仍有判据未落字
    python3 check_lease_liability.py --demo          # 打印一份六节齐的好样
    python3 check_lease_liability.py --selftest      # 逐档自测

退码 3 明确不等于合规：输出里会写「这不等于合规」。
"""
import re
import sys

SLUG = "cue-cn-lease-liability-cn"
CODES = ("LL-STRUCT", "LL-QUOTE", "LL-SPLIT", "LL-ASSET", "LL-LINE")
MARK_TEXTS = ("AI 整理初稿", "请回原文核对", "不构成投资建议")
SECTIONS = (
    "租赁负债",
    "使用权资产",
    "租赁期与折现率",
    "租赁变更与重估",
    "口径与未取到",
    "来源",
)
CONTENT_SECTIONS = SECTIONS[:4]

# 骨架拍：仅 LL-STRUCT 落字，其余四道未落字。rc=3 只在「零发条且仍有未落字」时给。
UNIMPLEMENTED = ("LL-QUOTE", "LL-SPLIT", "LL-ASSET", "LL-LINE")


def section_map(text):
    """→ ({节名: [(行号, 行)]}（dict 保文档出现序）, [野节／重复节说明])。

    重复节与认不出的节标题一样进 stray，且**其后正文不并入前一节**（cur = None）。
    不这么做的话，第二个同名节的正文会被偷偷并进第一次那个节，节序与缺口两向都看不出来。
    """
    out, stray, cur = {}, [], None
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            name = line[3:].strip()
            if name in SECTIONS:
                if name in out:
                    stray.append(f"重复节：{name}（第 {lineno} 行）")
                    cur = None
                else:
                    out[name] = []
                    cur = name
            else:
                stray.append(f"认不出的节标题：{name}（第 {lineno} 行）")
                cur = None
            continue
        if cur is not None:
            out[cur].append((lineno, line))
    return out, stray


def check_struct(text):
    """道一 LL-STRUCT：头部三件自标、六节齐且按序、野节／重复节。只判形，不判内容。"""
    out = []
    lines = text.splitlines()
    head = "\n".join(lines[:12])
    for mark in MARK_TEXTS:
        if mark not in head:
            out.append(f"LL-STRUCT L1 头部缺自标「{mark}」")
    secs, stray = section_map(text)
    # 取序的来源是**文档里的实际出现顺序**（secs 是 dict，3.7+ 保插入序），不是 SECTIONS。
    # 写成 `[s for s in SECTIONS if s in secs]` 会让 order 恒等于规范序，节序判据永远为假。
    order = [s for s in secs if s in SECTIONS]
    if order != list(SECTIONS):
        missing = [s for s in SECTIONS if s not in secs]
        if missing:
            out.append("LL-STRUCT L1 缺节：" + "、".join(missing))
        else:
            out.append("LL-STRUCT L1 节序错：" + " → ".join(order))
    for s in stray:
        out.append(f"LL-STRUCT L1 认不出的节标题／重复节：{s}")
    return out


CHECKS = {
    "LL-STRUCT": check_struct,
    "LL-QUOTE": None,
    "LL-SPLIT": None,
    "LL-ASSET": None,
    "LL-LINE": None,
}

DEMO = """# 示例材料（600000.SH）租赁登记稿

AI 整理初稿 ｜ 请回原文核对 ｜ 不构成投资建议
主体：示例材料（600000.SH）
报告期：2025 年年度报告·附注·租赁

## 租赁负债

- 租赁负债一年内到期〔口径：本期末〕1,200.00 万元「一年内到期的租赁负债为人民币 1,200.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 租赁负债一到三年到期〔口径：本期末〕2,400.00 万元「一到三年内到期的租赁负债为人民币 2,400.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 租赁负债三年以上到期〔口径：本期末〕3,600.00 万元「三年以上到期的租赁负债为人民币 3,600.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 未折现租赁付款额合计〔口径：本期末〕7,200.00 万元「未折现的租赁付款额合计为人民币 7,200.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 租赁负债账面余额〔口径：本期末〕6,900.00 万元「租赁负债账面余额为人民币 6,900.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]

## 使用权资产

- 使用权资产原值〔口径：本期末〕8,000.00 万元「使用权资产原值为人民币 8,000.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 使用权资产累计折旧〔口径：本期末〕2,400.00 万元「使用权资产累计折旧为人民币 2,400.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 使用权资产减值准备〔口径：本期末〕0.00 万元「使用权资产减值准备为零」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 使用权资产账面价值〔口径：本期末〕5,600.00 万元「使用权资产账面价值为人民币 5,600.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]

## 租赁期与折现率

- 租赁期〔口径：本期〕5 年「本集团租入资产的租赁期主要为 5 年」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 增量借款利率〔口径：本期〕4.75%「折现采用的增量借款利率为 4.75%」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 短期租赁与低价值资产租赁简化处理〔口径：本期〕[待人工]
- 租赁付款额〔口径：本期发生额〕1,440.00 万元「本期租赁付款额为人民币 1,440.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]

## 租赁变更与重估

- 本期新增使用权资产〔口径：本期发生额〕900.00 万元「本期新增使用权资产人民币 900.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 租赁变更影响〔口径：本期发生额〕150.00 万元「因租赁变更调增使用权资产人民币 150.00 万元」〔锚：2025 年年报·第 213 页·租赁〕[S1]
- 租赁期重估影响〔口径：本期发生额〕[待人工]

## 口径与未取到

- 未取到：无
- 口径：租赁负债按到期日分档逐行登记，分档一律取未折现的租赁付款额；使用权资产按原值、累计折旧、减值准备、账面价值四行登记。
  本件不评价租赁融资安排是否划算，也不预测以后期间租金。

## 来源

- [S1] 示例材料 2025 年年度报告·附注·租赁 | https://example.invalid/600000_2025_notes.pdf | 检索日 2025-04-20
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
        print("用法: check_lease_liability.py <稿.md> | --demo | --selftest")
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
    ("好样应零发条（仅 LL-STRUCT 落字，其余计不可判）", DEMO, 0),
    ("头部删掉「不构成投资建议」", DEMO.replace(" ｜ 不构成投资建议", "", 1), 1),
    ("删掉「使用权资产」整节", re.sub(r"## 使用权资产\n(.*?)(?=\n## )", "", DEMO, flags=re.S), 1),
    ("「来源」节写了两次（重复节记 stray）", DEMO + "\n## 来源\n\n- [S2] 重复登记的一份\n", 1),
    # 乱序回归档：六节都在、只把「来源」挪到「租赁变更与重估」之前。旧实现
    # `order = [s for s in SECTIONS if s in secs]` 让 order 恒等于规范序，这一档永远不红——
    # 本档就是那条死判据的护栏，不许删。分两步：先摘掉原「来源」节，再插到「租赁变更与重估」前。
    ("把「来源」整节挪到「租赁变更与重估」之前（六节齐，只错序）",
     _NO_SOURCE.replace(
         "## 租赁变更与重估\n",
         "## 来源\n\n- [S1] 示例材料 2025 年年度报告·附注·租赁 | "
         "https://example.invalid/600000_2025_notes.pdf | 检索日 2025-04-20\n\n## 租赁变更与重估\n", 1,
     ), 1),
)


def selftest():
    bad = 0
    for name, text, want in CASES:
        findings, unjudged = run(text)
        if want == 0:
            ok = (not findings)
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
