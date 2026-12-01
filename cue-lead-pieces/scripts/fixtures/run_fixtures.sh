#!/usr/bin/env bash
# run_fixtures.sh — 财报引文逐字核对（cue-lead-pieces）的离线样例 runner
#
# 三档：① 包内回归自测 → ② 好样走 verify 路径（该零发条）→ ③ 边界形逐枚单跑。
# 零网络、零计费、纯标准库；产物只落 ${TMPDIR:-/tmp} 下自建目录，跑完即删。
# 退码：0 三档全合期望；1 有不合（逐枚点名，附真实发条）；3 取值域故障
#       （脚本或夹具取不到、注入点没落地——不读成「零违例」）。
#
# 读的三枚都是**既有夹具，本 runner 一个字不改它们**：
#   good_lead_pack_sample.md  ＝ `cue.py brief` 的原样 stdout（第 45–46 行是两行可直接粘贴的证据 JSON）
#   omni_real_shape.json      ＝ Omni 回执的实测形制（文本合成、编号为假），本 runner 只取其中 inline_tools_call
#   fake_omni_bridge.py       ＝ 回归自测（档①）自己用；本 runner 不额外调用
#
# 两条实话，先说在前面：
#   * **本件的判据不发 `XX-CODE` 形码，发的是核对等级词**（`scripts/cue.py` 的 `check()` 返回
#     `status`，必要时加 `kind`：`verbatim` / `verbatim_elsewhere` / `not_found/edited` /
#     `not_found/table_restated` / `not_found/numbers_differ` / `not_found/absent` / `too_short`）。
#     所以下面「码集」取的就是这些等级词，形如 `not_found/edited`——**不为对齐别件的形制去改判据**。
#     `verbatim` 是绿码，不计入「发条」；零发条＝全部 `verbatim`。
#   * **每支注入先断言真的落地**：替换点在答案件里命中数不是恰好 1 处、或替换后与源件同值，
#     一律 exit 3 计「不可判」。注入静默没落地的场合，「该红没红」会被读成「判据漏判」，
#     实际是尺子没被放上去——这类假红比漏判更贵。
#
# 归属怎么保证：每支注入**只改一条证据行的一个字段**（引文／页码／来源），另一条证据行原样不动，
# 所以期望码集只会是那一支自己的等级词。跑出来少一枚或多一枚都判「不合」，不并成一个总数。
set -u

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FIX="$ROOT/scripts/fixtures"
CUE="$ROOT/scripts/cue.py"
REG="$ROOT/scripts/test_skill_regression.py"
GOOD="$FIX/good_lead_pack_sample.md"
OMNI="$FIX/omni_real_shape.json"

WORK="$(mktemp -d "${TMPDIR:-/tmp}/cue-lead-pieces.XXXXXX")" || {
  echo "3 取值域故障：临时目录没建成（TMPDIR=${TMPDIR:-未设} 是否存在、可写？）"; exit 3; }
[ -d "$WORK" ] || { echo "3 取值域故障：临时目录不存在"; exit 3; }
trap 'rm -rf "$WORK"' EXIT

for f in "$CUE" "$REG" "$GOOD" "$OMNI"; do
  [ -f "$f" ] || { echo "3 取值域故障：取不到 $f（不读成「夹具全过」）"; exit 3; }
done

bad=0
unk=0
tiers=0

DEMO="$WORK/DEMO"
ANS="$WORK/answer.json"

# 取码：从 verify 的落盘结果里现读，取的是**这一趟实际发了哪几道**，不是「我以为它发了哪几道」。
codes_of() {
  python3 -B - "$1" <<'PY'
import json, sys
r = json.load(open(sys.argv[1], encoding='utf-8'))['results']
c = sorted({x['status'] + ('/' + x['kind'] if x.get('kind') else '') for x in r if x['status'] != 'verbatim'})
print(','.join(c))
PY
}

# 跑一枚：run <标签> <答案件> <期望码集（空＝零发条）|*＝不核码集>
run() {
  local tag="$1" ans="$2" wantcodes="${3:-*}" out rc codes
  rm -f "$WORK/res.json"
  out="$(cd "$ROOT" && python3 -B "$CUE" verify "$DEMO" --json "$ans" --out "$WORK/res.json" 2>&1)"; rc=$?
  if [ "$rc" -ne 0 ] || [ ! -f "$WORK/res.json" ]; then
    echo "  不可判 $tag：verify 没跑成（退码 $rc），不读成「零违例」"
    printf '%s\n' "$out" | sed 's/^/      /'
    unk=$((unk + 1)); return 1
  fi
  codes="$(codes_of "$WORK/res.json")"
  if [ "$wantcodes" = '*' ] || [ "$codes" = "$wantcodes" ]; then
    echo "  ok   $tag（退码 $rc｜码 ${codes:-无}）"
    return 0
  fi
  echo "  不合 $tag：期望码 ${wantcodes:-无}，实发码 ${codes:-无}"
  printf '%s\n' "$out" | sed 's/^/      /'
  bad=$((bad + 1)); return 1
}

# 一支注入：mutate <源答案> <目标答案> <选中哪条证据的引文> <字段> <原值> <新值> <标签>
# 先按引文**锁定唯一一条证据**（两条证据的 page／source 相同，只按字段值选会命中 2 处），
# 再改它那一个字段。锁定不唯一或替换后同值即判取值域故障（不计「不合」）。
mutate() {
  local src="$1" dst="$2" pick="$3" field="$4" old="$5" new="$6" tag="$7"
  if ! python3 -B - "$src" "$dst" "$pick" "$field" "$old" "$new" <<'PY'
import json, sys
src, dst, pick, field, old, new = sys.argv[1:7]
d = json.load(open(src, encoding='utf-8'))
ev = [e for s in d.get('signals') or [] for e in s.get('evidence') or []]
hit = [e for e in ev if str(e.get('quote')) == pick]
if len(hit) != 1:
    sys.exit('按引文选中的证据是 %d 条（须恰好 1 条）' % len(hit))
if str(hit[0].get(field)) != str(old):
    sys.exit('选中证据的 %s 现值不是给的原文片段' % field)
hit[0][field] = int(new) if field == 'page' else new
if json.dumps(d, ensure_ascii=False) == json.dumps(json.load(open(src, encoding='utf-8')), ensure_ascii=False):
    sys.exit('替换后与源件同值')
open(dst, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False))
PY
  then
    echo "  不可判 $tag：注入没落地（选中不唯一或片段对不上答案件，不读成「判据漏判」）"
    unk=$((unk + 1)); return 1
  fi
  return 0
}

# ---------------------------------------------------------------- 铺数据目录
# 与样例自己写明的复跑形制同一条路：取 omni_real_shape.json 的 inline_tools_call，ingest 成 DIR。
# 这一趟零网络：正文就在夹具里，不取 PDF、不发请求。
echo '档⓪ 铺数据目录（取包内夹具，零网络）'
if python3 -B - "$OMNI" "$WORK/in_full.json" <<'PY' && \
   (cd "$ROOT" && python3 -B "$CUE" ingest "$DEMO" --omni "$WORK/in_full.json" --sid ANN-1 \
      --kind announcement --date 2026-10-01 --title '关于逾期债务的公告（合成样件）' \
      --company '合成测试主体（synthetic）' --market CN)
import json, sys
fx = json.load(open(sys.argv[1], encoding='utf-8'))
json.dump(fx['inline_tools_call'], open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
PY
then
  :
else
  echo '  不可判 数据目录没铺成（夹具或 ingest 取不到）'
  unk=$((unk + 1))
fi

# 从好样里取那两行证据 JSON，原样拼成 answer.json——不编一条新证据。
if python3 -B - "$GOOD" "$ANS" <<'PY'; then
import json, sys
evs = []
for line in open(sys.argv[1], encoding='utf-8'):
    s = line.strip()
    if s.startswith('{"source"'):
        evs.append(json.loads(s.split('  # ')[0]))
if len(evs) != 2:
    sys.exit('好样里的证据行是 %d 行（须 2 行）' % len(evs))
json.dump({'signals': [{'rank': 1, 'title': '样例线索', 'explanation': '引文原样取自包内好样',
                        'evidence': evs}]},
          open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
PY
  :
else
  echo '  不可判 好样证据行取不到（夹具形制变了）'
  unk=$((unk + 1))
fi

echo '档① 包内回归自测（12 支用例，含引文四级判定与 --fix 回写）'
tiers=$((tiers + 1))
out="$(cd "$ROOT" && python3 -B "$REG" 2>&1)"; rc=$?
printf '%s\n' "$out" | grep -E '^(OK|FAILED|Ran )' | sed 's/^/  /'
echo "  实发退码=$rc｜期望=0"
if [ "$rc" -eq 0 ]; then echo '  → 合'; else echo '  → 不合'; bad=$((bad + 1)); fi

echo '档② 好样逐枚单跑（brief 原样 stdout 里那两行证据，须全部 verbatim）'
tiers=$((tiers + 1))
run '好样 good_lead_pack_sample.md（零发条）' "$ANS" ''

echo '档③ 边界形逐枚单跑（每支注入只改一条证据的一个字段；每支只红自己那道）'
tiers=$((tiers + 1))

# 证据一（页 2 的那句），注入点就是它自己那一句；证据二（页 2 的表头行）全程原样不动。
Q1='一、新增诉讼情况公司作为被告的诉讼事项有 12 件，金额 3.40 亿元。'
P1=2
S1='ANN-1'

# ① 引文中间删一个词（删「金额 」）→ 只红 not_found/edited
if mutate "$ANS" "$WORK/e-edited.json" "$Q1" quote "$Q1" \
  '一、新增诉讼情况公司作为被告的诉讼事项有 12 件，3.40 亿元。' '删词'; then
  run '引文删一个词 → 只红 not_found/edited' "$WORK/e-edited.json" 'not_found/edited'
fi

# ② 数字改了（3.40→4.40，原文里没有 440）→ 只红 not_found/numbers_differ
if mutate "$ANS" "$WORK/e-num.json" "$Q1" quote "$Q1" \
  '一、新增诉讼情况公司作为被告的诉讼事项有 12 件，金额 4.40 亿元。' '数字改了'; then
  run '引文数字改成原文没有的 → 只红 not_found/numbers_differ' "$WORK/e-num.json" 'not_found/numbers_differ'
fi

# ③ 表格被改写成句子（每个数字都在同一页上，但没人这么写过）→ 只红 not_found/table_restated
if mutate "$ANS" "$WORK/e-restated.json" "$Q1" quote "$Q1" \
  '公司涉诉情况汇总如下：建设工程施工/采购类 7 件 2.10 亿元，其他 5 件 1.30 亿元，共计 12 件 3.40 亿元。' '表格改写成句'; then
  run '引文把表格改写成了句子 → 只红 not_found/table_restated' "$WORK/e-restated.json" 'not_found/table_restated'
fi

# ④ 整句原文里没有 → 只红 not_found/absent（注意：注入点保留完整句形与数字族，别让它落进 edited）
if mutate "$ANS" "$WORK/e-absent.json" "$Q1" quote "$Q1" \
  '公司董事会已决定向法院申请破产重整，并已通知全部债权人。' '原句不存在'; then
  run '引文原句在原文里不存在 → 只红 not_found/absent' "$WORK/e-absent.json" 'not_found/absent'
fi

# ⑤ 原句一字不差、只是页码注错（2→4，超出 ±1）→ 只红 verbatim_elsewhere
if mutate "$ANS" "$WORK/e-elsewhere.json" "$Q1" page "$P1" 4 '页码注错'; then
  run '原句在、页码注错到 ±1 外 → 只红 verbatim_elsewhere' "$WORK/e-elsewhere.json" 'verbatim_elsewhere'
fi

# ⑥ 引文被截到判据的短句线以下（< 8 字）→ 只红 too_short
if mutate "$ANS" "$WORK/e-short.json" "$Q1" quote "$Q1" '逾期债务' '截成短句'; then
  run '引文短到认不出（<8 字）→ 只红 too_short' "$WORK/e-short.json" 'too_short'
fi

# ⑦ 对照样：去掉全部空白与标点 → 须零发条（判据本就忽略空白与标点，不是放水）
if mutate "$ANS" "$WORK/c-punct.json" "$Q1" quote "$Q1" \
  '一 新增诉讼情况 公司作为被告的诉讼事项有 12 件 金额 3.40 亿元' '对照·空白与标点'; then
  run '对照·空白与标点差异不误伤（零发条）' "$WORK/c-punct.json" ''
fi

# ⑧ 对照样：页码偏 1 页（2→3）→ 须零发条（±1 是本件写明的判据）
if mutate "$ANS" "$WORK/c-plus1.json" "$Q1" page "$P1" 3 '对照·±1 页'; then
  run '对照·页码偏 1 页不误伤（零发条）' "$WORK/c-plus1.json" ''
fi

# ⑨ 对照样：来源写成文件名 ANN-1.jsonl → 须零发条（来源解析认扩展名）
if mutate "$ANS" "$WORK/c-srcext.json" "$Q1" source "$S1" 'ANN-1.jsonl' '对照·来源带扩展名'; then
  run '对照·来源写成文件名不误伤（零发条）' "$WORK/c-srcext.json" ''
fi

echo '----'
echo "档数=$tiers（由上面逐档现报）｜不合=$bad｜不可判=$unk"
if [ "$unk" -gt 0 ]; then echo '有档取值域故障，整趟按 3 读，不并入「不合」。'; exit 3; fi
if [ "$bad" -gt 0 ]; then exit 1; fi
exit 0
