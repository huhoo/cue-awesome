#!/usr/bin/env python3
"""site 构建口（M462 裁定后形制）：从主仓 **origin/main** 生成公开落地页，写进站点仓，禁手抄。

用法（在主仓 cue-awesome 里跑）:
  python3 scripts/build_site.py            # 默认 --ref origin/main，写进 /data/sdc1/work/cue-skills-site/
  python3 scripts/build_site.py --ref origin/main \
      --site-root /data/sdc1/work/cue-skills-site \
      --base-url https://huhoo.github.io/cue-skills-site

取数口径（**钉 origin/main，不取本地 HEAD、更不取脏工作树**——M462 裁定第二格）：
  名册与正文一律从 `origin/main` 取：`git ls-tree -r -z --name-only <sha>` 列文件、
  `git cat-file blob <sha>:<path>` 取正文。未签未推的包**不会**出现在站点上，
  否则等于给访客指一条 404 的装路（第 24 枚 `cn-table-to-chart` 即此例：本地在、origin/main 无）。
  ref 解析不到就 rc=2 响亮失败，**不降级**到工作树——降级等于绕掉这格裁定。
  所以本件必须在带 `origin/<branch>` 引用的检出面里跑，不能在 `git archive` 解出来的树里跑。
站点落点（M462 裁定第一格：站点不住在包仓里）：产物写进站点仓（默认 `/data/sdc1/work/cue-skills-site`，
  这是本机路径、由 `--site-root` 覆盖；构建口不猜远端机器上的位置）——
  `index.html` ＋ `skills/<包名>.html` ＋ `robots.txt` ＋ `sitemap.xml`。包仓内不留对外 HTML。
M481 两格（枚数不再靠人记得去改）：
  · 站点 `README.md` 里那句「页面枚数＝…（本次 N 枚…）」由本件**写入**——N 由取数面名册现算，
    人不手改；那一行不在 README 里时按锚点补上（锚＝「- 唯一真值源」行前，再不行追加到文末）。
  · 自报行做成**四数并列**：名册 ∥ 页 ∥ loc ∥ README 数字，恒等式＝前三数相等且 `loc == 页 + 1`
    （sitemap 多一条 index 的 loc，这是事实不是笔误）。任一条不成立即 **rc=1 并点名差在哪**。
  · `--check` 只核不生成：给发布前/事后复核用（有人手改页面、改名、少产一页都会转红）。
页面内容规则（逐字取现值，本件不代写任何能力句）：
  · 能力句 = 该枚 `SKILL.md` frontmatter 的 `summary`／`description` 现值；
  · 安装式 = 该枚包内面文里「本枚主路安装式」那一原句（README.md → README.en.md → SKILL.md → 其余面文），
    命令串按正则原样截取（反引号式、围栏块裸行式、散文裸式都认）；面文没有则写事实句，不代写；
  · 示例三级回退：①该枚随包样例件（assets／examples／references 下非 README 件，名含 卡／日报／速读／研读／
    备忘／纪要／台账／preview／worked-example 等）→ ②面文「示例／输出／样例」标题下的**产物形**围栏块
    （首行是命令的、命令过半的、文件清单形的都不算——那是跑法或导览，不是输出）→
    ③该枚 `scripts/fixtures/good*.md`（**机检守护样例，不是用户产物、也不是某次运行结果**，caption 必须这样写明）；
    三级都没有就写「该枚面文未含可复制的样例输出」，不代写、不补常识；
  · 版本：页内不嵌活版本号，指向该枚 frontmatter 与 CHANGELOG 现值。
路径处理：复制文字里的包内相对指路，仅当该路径在取数面上真实存在时，才改写成
  `https://github.com/huhoo/cue-awesome/blob/main/<包>/<路径>`；不存在原样留着，不造链。
示例块三条（M485，6.1 抽判的 major 落在这格）：
  ① 只收「样例件分隔形制之后的产物本体段」——样例件类（file／guard）先过 `product_body()`；
     取不到分隔符就整格退回「该枚面文未含可复制的样例输出」并在自报行出声，绝不拿头部说明凑数
     （`ALLOW_NOSEP = True` 是另一读法：放行「整件即产物」的成品卡，覆盖面差 2 枚，自报行写明用了哪种）。
  ② 常驻判据（落成尺，不靠人读）：逐页核 示例块首行不含说明性词（`EXPLANATORY`）∥ 与取数面上该来源件
     分隔后段逐字同 ∥ 页底钩子行在场；任一条不成立 → 自报行点名并 rc=1。
  ③ 页上不留在站上不可跟随的指路：样例块里凡出现用反引号包起的相对路径（点了会 404、闸按指路判它），
     该候选整段弃用——宁缺勿断链。因此示例块内**不做任何路径改写**（把 `pathlib.Path('…')` 里的路径换成
     浏览页 URL 等于把能跑的片段改成不能跑的，6.1 在 cue-lead-pieces 那页逮到的即此病）。
钩子行（M485 第三格）：每页底部一行把读者递给官方产品件（`cue-omni-reader`／`cue-research` 的 skills CLI 式），
  句里零单价、零费率、零换算（§5-1），域与额度指向服务端现值（§5-3），不写工具数（§5-2）。
确定性：无时间戳、排序遍历、LF 行尾、CSS 内联；同一 ref 跑两次逐字节同。

发布链上「闸看不见站外面」这一格（M462 裁定第四格；限度写进代码，不只写在人脑子里）：
  包仓的 `scripts/check_public_hygiene.py` 面册由 `--list` 决定，**站点不在包仓 ⇒ `--list` 不含站外面**
  （实测：本仓 `--list` 现读 site 面 0 枚）。仓级跑绿不代表站点干净，所以 push 前必须逐面扫：
      文件全集 = `find . -type f -not -path './.git/*' | wc -l`（站点仓内跑）
      逐面跑   = `python3 <主仓>/scripts/check_public_hygiene.py --file <站点仓>/<每个文件>`
  判据＝**扫过枚数 == 站点仓文件枚数**，且每面 rc=0；这一步由维护者在 push 前执行。
"""
import argparse
import html
import pathlib
import re
import subprocess
import sys

REPO_SLUG = 'huhoo/cue-awesome'
LINK_BRANCH = 'main'
DEFAULT_BASE_URL = 'https://huhoo.github.io/cue-skills-site'
DEFAULT_SITE_ROOT = '/data/sdc1/work/cue-skills-site'
HEAD_SAMPLE = re.compile(r'^(#{1,6})[^\n]*?(示例|输出|样例|样张|形态|成品|长什么样|Example|Output)'
                         r'[^\n]*$', re.M | re.I)
FENCE = re.compile(r'```[a-zA-Z0-9]*\n(.*?)```', re.S)
CMD_LINE = re.compile(r'^\s*(?:\$\s*|cd |bash |sh |python3? |pip |npx |npm |git |curl |grep |awk |'
                      r'sed |ls |cat |unzip |mkdir |export )')
FILE_LIST = re.compile(r'^\s*[A-Za-z0-9_./\-]+\.(md|py|sh|json|csv|yaml|yml)\b')
TOKEN_PATH = re.compile(r'(?:\.\./)*(?:[A-Za-z0-9_.\-]+/)+[A-Za-z0-9_.\-]+')
SAMPLE_FILE_RX = re.compile(r'(卡|日报|速读|研读|备忘|纪要|台账|preview|worked-example|sample|example)')
GOOD_FIXTURE = re.compile(r'^scripts/fixtures/good[^/]*\.md$')
EXCLUDE_NAMES = {'readme.md', 'license.md', 'changelog.md', 'notice.md'}
MAX_SAMPLE = 900
# M485 ①的字面执行开关：False＝严格，样例件没有分隔形制就整格退回缺口句；
# True＝宽松，仅放行「整件即产物」的随包样例件（assets／examples 下的成品卡）。两种读法的覆盖面都写进自报行。
ALLOW_NOSEP = False


# M485 第三格：把读者递给产品件的那一行。零单价、零费率、零换算（§5-1）；域与额度都指向服务端现值
# （§5-3）；不承诺未开放域、不写工具数（§5-2）。这一行也是常驻判据要逐页核在场的内容。
HOOK_CMD_A = 'npx skills add huhoo/cue-skills --skill cue-omni-reader'
HOOK_CMD_B = 'npx skills add huhoo/cue-skills --skill cue-research'
HOOK_MARK = ('想让 agent 直接读原始材料：官方产品件 ' + HOOK_CMD_A + '（深度调研用 ' + HOOK_CMD_B +
             '）；数据腿由 Cue 通道提供，配一把 API key 即可用现值开放的域，额度以服务端返回为准。')


def looks_like_output(body: str) -> bool:
    """示例槽只收产物形：命令开头／命令过半／文件清单形都不算。"""
    lines = [l for l in body.splitlines() if l.strip()]
    if not lines or CMD_LINE.match(lines[0]):
        return False
    if sum(1 for l in lines if CMD_LINE.match(l)) / len(lines) >= 0.5:
        return False
    return sum(1 for l in lines if FILE_LIST.match(l)) < 3


class Src:
    """取数面＝某个 git ref（默认 origin/main）。解析不到即报错，不降级到工作树。"""

    def __init__(self, repo: pathlib.Path, ref: str):
        self.repo, self.ref = repo, ref
        chk = subprocess.run(['git', 'rev-parse', '--verify', f'{ref}'],
                             cwd=repo, capture_output=True, text=True)
        if chk.returncode != 0:
            raise SystemExit(f'ERROR: 取数面 ref 解析不到：{ref}（{chk.stderr.strip()[:80]}）——'
                             '本件钉远端分支取数、不降级到工作树；请在带该 ref 的检出面里跑。')
        self.sha = chk.stdout.strip()
        out = subprocess.run(['git', 'ls-tree', '-r', '-z', '--name-only', self.sha],
                             cwd=repo, capture_output=True, check=True).stdout
        self.paths = {p.decode() for p in out.split(b'\0') if p}
        self.cache = {}

    def packages(self):
        return sorted({r.split('/')[0] for r in self.paths
                       if r.count('/') == 1 and r.endswith('/SKILL.md')})

    def pkg_files(self, name: str):
        pre = name + '/'
        return sorted(p[len(pre):] for p in self.paths if p.startswith(pre))

    def read(self, name: str, rel: str) -> str:
        path = f'{name}/{rel}'
        if path not in self.paths:
            return ''
        if path not in self.cache:
            self.cache[path] = subprocess.run(
                ['git', 'cat-file', 'blob', f'{self.sha}:{path}'],
                cwd=self.repo, capture_output=True, text=True, check=True).stdout
        return self.cache[path]

    def exists(self, name: str, rel: str) -> bool:
        return f'{name}/{rel}' in self.paths


def rebase_paths(text: str, name: str, src: Src):
    """只把取数面上真实存在的包内路径改成 GitHub blob 链接；不存在原样留着（不造链）。"""
    n = 0

    def sub(m):
        nonlocal n
        rel = re.sub(r'^(?:\.\./)+', '', m.group(0))
        if src.exists(name, rel):
            n += 1
            return f'https://github.com/{REPO_SLUG}/blob/{LINK_BRANCH}/{name}/{rel}'
        return m.group(0)

    return TOKEN_PATH.sub(sub, text), n


def frontmatter(txt: str) -> dict:
    import yaml
    m = re.match(r'^---\n(.*?)\n---\n', txt, re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def install_line(src: Src, name: str):
    rx = re.compile(r'npx skills add huhoo/cue-awesome --skill ' + re.escape(name) + r'(?![a-z0-9-])')
    top = ('README.md', 'README.en.md', 'SKILL.md')
    order = list(top) + [f for f in src.pkg_files(name)
                         if f.endswith('.md') and f not in top]
    for face in order:
        for line in src.read(name, face).splitlines():
            m = rx.search(line)
            if m:
                return face, m.group(0).strip()
    return None, None


def cut(text: str, limit: int) -> str:
    out, n = [], 0
    for ln in text.splitlines():
        if n + len(ln) + 1 > limit:
            break
        out.append(ln)
        n += len(ln) + 1
    return '\n'.join(out)


EXPLANATORY = re.compile(r'怎么复跑|如何复跑|复跑方式|这枚文件是什么|文件是什么|下面分隔线|'
                       r'使用说明|运行方式|目录导览|本文件说明|边界说明')


# 样例块里的「反引号包起来的相对路径」在站上无法跟随（点了会 404）——闸也按指路判它。
# 逐字同与不留断链只能二选一，本件选不留断链：含此类 token 的候选整段弃用，退到下一级来源或如实缺口句。
UNFOLLOWABLE = re.compile(r'`(?:\./)?(?:[A-Za-z0-9_.\-]+/)+[A-Za-z0-9_.\-]+`')
# 文档形（说明书）判据，只管面文围栏级（fenced）候选：那块若是「依赖与代价／只读不执行／登记发现」这类
# 自述段，它是说明书不是产物（6.1 在 skill-review-cn 那页逮到的正是这一形）。编号小节（## 一、…）不进这条——
# 多枚成品卡的契约本体就是编号分节，用它会把真产物误杀退掉。
DOCISH = re.compile(r'依赖与|两条路的代价|不执行被检件|只读、不执行|机检按此判|登记的发现全部带')


def docish_head(body: str) -> bool:
    # fenced 级专用：块前六行含说明性词或说明书自述即弃用
    head = '\n'.join([l for l in body.splitlines() if l.strip()][:6])
    return bool(EXPLANATORY.search(head) or DOCISH.search(head))


def product_body(text: str):
    """M485 ①：只收分隔形制之后的产物本体段（lp／ldt 那两枚用的是 M480 定的分隔形制）。

    返回 (产物段或 None, 形态标记)。标记：
      'after-sep'              行内有独立 --- 分隔行，取其之后；
      'front-matter-closed'    首行是 ---（YAML 头），取闭合分隔行之后；
      'unclosed-front-matter'  首行 --- 但没有闭合 ⇒ None（不猜）；
      'no-sep'                 整件无分隔行（只有「整件即产物」的随包样例件可走这条）；
      'empty'                  空件。
    """
    lines = text.splitlines()
    if not lines:
        return None, 'empty'
    if lines[0].strip() == '---':
        closes = [i for i, l in enumerate(lines[1:], 1) if l.strip() == '---']
        if not closes:
            return None, 'unclosed-front-matter'
        return '\n'.join(lines[closes[0] + 1:]).strip('\n'), 'front-matter-closed'
    seps = [i for i, l in enumerate(lines) if l.strip() == '---']
    if seps:
        return '\n'.join(lines[seps[0] + 1:]).strip('\n'), 'after-sep'
    return text.rstrip('\n'), 'no-sep'


def sample_block(src: Src, name: str):
    """三级回退：随包样例件 → 面文产物形围栏块 → scripts/fixtures/good*.md（机检守护样例）。

    样例件类一律过 `product_body()`：只收分隔符之后的产物本体段；guard 级取不到分隔符就退回缺口句
    （守护夹具的头部本来就是说明，不配当「示例」对外）；file 级无分隔行时整件即产物，放行但仍受
    `EXPLANATORY` 常驻判据管。返回 (级别, 来源, 正文, 形态)。
    """
    cands = [rel for rel in src.pkg_files(name)
             if rel.endswith('.md') and rel.split('/')[0] in ('assets', 'examples', 'references')
             and rel.split('/')[-1].lower() not in EXCLUDE_NAMES
             and SAMPLE_FILE_RX.search(rel.split('/')[-1])
             and len(src.read(name, rel)) >= 400]
    for rel in cands:
        body, how = product_body(src.read(name, rel))
        if not body or len(body.strip()) < 40:
            continue
        if how == 'no-sep' and not ALLOW_NOSEP:
            continue
        if EXPLANATORY.search((body.splitlines() or [''])[0]) or UNFOLLOWABLE.search(body):
            continue
        return 'file', rel, cut(body, MAX_SAMPLE), how
    for face in ('README.md', 'README.en.md', 'SKILL.md'):
        txt = src.read(name, face)
        if not txt:
            continue
        for m in HEAD_SAMPLE.finditer(txt):
            for fb in FENCE.finditer(txt[m.end():]):
                body = fb.group(1).rstrip('\n')
                first = (body.splitlines() or [''])[0]
                if len(body.strip()) >= 120 and looks_like_output(body) \
                        and not docish_head(body) and not UNFOLLOWABLE.search(body):
                    return 'fenced', face, body, 'fenced'
    goods = [rel for rel in src.pkg_files(name) if GOOD_FIXTURE.match(rel)]
    for rel in goods:
        body, how = product_body(src.read(name, rel))
        if not body or (how == 'no-sep' and not ALLOW_NOSEP) or len(body.strip()) < 40:
            continue
        if EXPLANATORY.search((body.splitlines() or [''])[0]) or UNFOLLOWABLE.search(body):
            continue
        return 'guard', rel, cut(body, MAX_SAMPLE), how
    return None, None, None, None


def page_sample_body(page_text: str):
    """从页面里取回示例块正文（已去 HTML 转义）与它的来源路径；缺口句返回 (None, None)。"""
    import html as _h
    if '<h2>示例输出</h2>' not in page_text:
        return None, (None, None), '无示例段标题'
    seg = page_text.split('<h2>示例输出</h2>', 1)[1].split('<h2', 1)[0]
    pre = re.search(r'<pre><code>(.*?)</code></pre>', seg, re.S)
    if not pre:
        return None, (None, None), ('缺口句' if '不代写示例' in seg else '示例段既无代码块也无缺口句')
    cap_tag = re.search(r'<p class="cap"([^>]*)>', seg, re.S)
    head = cap_tag.group(1) if cap_tag else ''
    tm = re.search(r'data-tier="([^"]*)"', head)
    sm = re.search(r'data-src="([^"]*)"', head)
    return _h.unescape(pre.group(1)), (tm.group(1) if tm else None, sm.group(1) if sm else None), 'ok'


def verify_pages(src: Src, names, skills_dir: pathlib.Path):
    """M485 常驻判据（不靠人读，落成尺）：逐页核四件事，返回问题清单（空＝合格）。
       ①页内在场；②页底钩子行在场；③示例块首行不得是说明性词；
       ④示例块与「取数面上该枚来源件分隔符之后那段」逐字同（fenced 级不比，它来自面文正文）。
    """
    problems = []
    for name in names:
        f = skills_dir / f'{name}.html'
        if not f.is_file():
            problems.append(f'{name}: 页文件不在场')
            continue
        t = f.read_text(encoding='utf-8')
        if HOOK_MARK not in t:
            problems.append(f'{name}: 缺产品件钩子行')
        body, (tier, rel), state = page_sample_body(t)
        if state != 'ok':
            if state != '缺口句':
                problems.append(f'{name}: 示例段状态异常 → {state}')
            continue
        first = (body.splitlines() or [''])[0]
        if EXPLANATORY.search(first):
            problems.append(f'{name}: 示例块首行命中说明性词 →「{first[:40]}」')
        if UNFOLLOWABLE.search(body):
            problems.append(f'{name}: 示例块含站上不可跟随的反引号相对路径')
        if tier not in ('file', 'guard', 'fenced'):
            problems.append(f'{name}: 有示例块但 caption 缺 data-tier/data-src（块与出处必须同进退）')
        elif (docish_head(body) if tier == 'fenced'
              else EXPLANATORY.search((body.splitlines() or [''])[0])):
            problems.append(f'{name}: 示例块头部呈说明段形，不该当产物上页')
        if tier in ('file', 'guard'):
            txt = src.read(name, rel or '')
            if not txt:
                problems.append(f'{name}: 来源 {rel} 在取数面上不存在')
                continue
            want, how = product_body(txt)
            if how == 'no-sep' and not ALLOW_NOSEP:
                problems.append(f'{name}: {tier} 级来源 {rel} 无分隔形制，不该出现在页上')
                continue
            want = cut(want, MAX_SAMPLE) if want else ''
            if want.rstrip() != body.rstrip():
                problems.append(f'{name}: 示例块与取数面 {rel} 的分隔后段不逐字同')
    return problems


BOUNDARY_STRONG = re.compile(r'不适合|不提供|不给|不代|不作|不替代|不承诺|不出|不评级|不预测')


def boundary_sentence(desc: str) -> str:
    """取一条面向读者的边界句：优先「不适合／不提供／不代」段，再退「不…」短段；都没有就空。"""
    segs = [x.strip() for x in re.split(r'[；。]', desc) if x.strip()]
    strong = [x for x in segs if BOUNDARY_STRONG.search(x)]
    if strong:
        return strong[0]
    weak = [x for x in segs if re.match(r'^(不|仅|需|全部|判断|评级|目标价)', x)
            or re.search(r'待人工|留人工|以.*为准', x)]
    weak = [x for x in weak if len(x) <= 80]
    return weak[0] if weak else ''


CSS = ('body{max-width:46rem;margin:2.5rem auto 4rem;padding:0 1.1rem;'
       'font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans CJK SC",sans-serif;'
       'color:#1c1c1c;background:#fff}h1{font-size:1.5rem;margin:.2rem 0 .1rem}'
       'h2{font-size:1.05rem;margin:2rem 0 .5rem;color:#333}.sub{color:#555;margin:0 0 1.4rem}'
       '.card{border:1px solid #e3e3e3;border-radius:8px;padding:.9rem 1rem;margin:.7rem 0}'
       'pre{background:#f6f6f6;border-radius:6px;padding:.75rem .85rem;overflow-x:auto;'
       'font-size:.86rem;line-height:1.5}code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}'
       'a{color:#0b5cad}.note{color:#555;font-size:.9rem}.cap{color:#666;font-size:.82rem;margin:.3rem 0 0}'
       '.grid{display:grid;gap:.55rem}@media(max-width:640px){body{margin-top:1.4rem}}')


def page_shell(title: str, meta_desc: str, canonical: str, body: str) -> str:
    return ('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{html.escape(title)}</title>\n'
            f'<meta name="description" content="{html.escape(meta_desc[:150])}">\n'
            f'<link rel="canonical" href="{html.escape(canonical)}">\n'
            f'<style>{CSS}</style>\n</head>\n<body>\n' + body + '\n</body>\n</html>\n')


README_COUNT_RX = re.compile(r'^-\s*页面枚数.*$')


def sync_readme_count(site_root: pathlib.Path, count: int) -> tuple[str, int]:
    """把站点 README 的「本次 N 枚」那句交给生成器：N 现算，人不手改。返回 (状态, 行号)。"""
    line = (f'- 页面枚数 = 生成时主仓已发布树含 `SKILL.md` 的目录枚数（本次 {count} 枚；'
            '**由构建口写入，人不手改**，随重导变化）')
    f = site_root / 'README.md'
    if not f.is_file():
        f.write_text('# cue-skills-site' + chr(10) + chr(10) + line + chr(10), encoding='utf-8', newline=chr(10))
        return '新建 README.md 并写入枚数句', 3
    lines = f.read_text(encoding='utf-8').splitlines()
    hits = [i for i, l in enumerate(lines, 1) if README_COUNT_RX.match(l)]
    if hits:
        lines[hits[0] - 1] = line
        f.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline=chr(10))
        return '该行由构建口覆写', hits[0]
    anchors = [i for i, l in enumerate(lines, 1) if l.startswith('- 唯一真值源')]
    pos = anchors[0] - 1 if anchors else len(lines)
    lines.insert(pos, line)
    f.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline=chr(10))
    return ('按锚点补入该行' if anchors else '追加到文末'), pos + 1


def readme_count(site_root: pathlib.Path):
    f = site_root / 'README.md'
    if not f.is_file():
        return None, None
    for i, l in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
        if README_COUNT_RX.match(l):
            m = re.search(r'本次\s*(\d+)\s*枚', l)
            return (int(m.group(1)) if m else None), i
    return None, None


def one_page(src: Src, name: str, skills_dir: pathlib.Path, base_url: str,
             rebases: dict, no_inst: list, no_smp: list):
    fm = frontmatter(src.read(name, 'SKILL.md'))
    summary = str(fm.get('summary') or '').strip()
    desc = str(fm.get('description') or summary).strip().replace('\n', ' ')
    disp = str(fm.get('displayName') or name).strip()
    inst_face, inst_cmd = install_line(src, name)
    tier, smp_src, smp_body, smp_how = sample_block(src, name)
    bd = boundary_sentence(desc)
    summary, r1 = rebase_paths(summary, name, src)
    desc, r2 = rebase_paths(desc, name, src)
    bd, r3 = rebase_paths(bd, name, src)
    # M485：示例块**不做路径改写**——里面可能是代码或命令，把可跟读的路径换成浏览页 URL，
    # 等于把能跑的片段改成不能跑的（6.1 在 cue-lead-pieces 那页逮到的「pathlib 去读 GitHub URL」即此病）。
    rebases[name] = r1 + r2 + r3
    if not inst_cmd:
        no_inst.append(name)
    if not smp_body:
        no_smp.append(name)
    parts = [f'<h1>{html.escape(disp)}</h1>',
             f'<p class="sub"><code>{html.escape(name)}</code> · 场景 skill · 全部列表见 '
             f'<a href="../">index</a></p>',
             '<h2>这枚做什么</h2>',
             f'<div class="card">{html.escape(summary)}</div>']
    if desc and desc != summary:
        parts += ['<h2>能力与边界（原文完整描述）</h2>', f'<div class="card">{html.escape(desc)}</div>']
    if bd:
        parts += ['<h2>边界句</h2>', f'<p class="note">{html.escape(bd)}</p>']
    parts.append('<h2>安装</h2>')
    if inst_cmd:
        parts += [f'<pre><code>{html.escape(inst_cmd)}</code></pre>',
                  f'<p class="cap">该行取自该枚包内面文（{html.escape(inst_face)}）原句，非本页撰写；'
                  '版本与变更以该枚 frontmatter 与该枚 CHANGELOG 现值为准。</p>']
    else:
        parts.append('<p class="note">该枚包内面文未含主路安装式原句；本页不代写命令。</p>')
    parts.append('<h2>示例输出</h2>')
    if smp_body:
        if tier == 'guard':
            cap = (f'<p class="cap" data-tier="guard" data-src="{html.escape(smp_src)}">'
                   f'取自该枚包内样例件 <code>{html.escape(smp_src)}</code>'
                   '——机检守护样例，不是用户产物、也不是某次运行结果；'
                   '只收该件分隔形制之后的产物本体段。</p>')
        else:
            lead = {'file': '逐字节取自该枚包内随包样例件 ', 'fenced': '逐字节取自该枚包内面文 '}[tier]
            howtxt = ('（整件即产物，该件无分隔行）' if smp_how == 'no-sep'
                      else '（取该件分隔形制之后的产物本体段）')
            cap = (f'<p class="cap" data-tier="{tier}" data-src="{html.escape(smp_src)}">'
                   f'{lead}<code>{html.escape(smp_src)}</code>{howtxt}。'
                   '词面与包内一致，其中路径未改写。</p>')
        parts += [f'<pre><code>{html.escape(smp_body)}</code></pre>', cap]
    else:
        parts.append('<p class="note">该枚未带可复制的产物本体段（面文里没有样例件，或样例件未按'
                     '「---」分隔形制把产物段标出来）；本页不代写示例，也不拿文件头部说明凑数。</p>')
    parts += ['<h2>出处</h2>',
              f'<p class="note">源码与完整说明：'
              f'<a href="https://github.com/{REPO_SLUG}/tree/{LINK_BRANCH}/{html.escape(name)}">'
              f'{REPO_SLUG}/{html.escape(name)}</a>；许可与来源说明见主仓 LICENSE 与 NOTICE。</p>',
              f'<p class="note">{HOOK_MARK}</p>']
    (skills_dir / f'{name}.html').write_text(
        page_shell(f'{disp} · {name}', summary or desc,
                   f'{base_url.rstrip("/")}/skills/{name}.html', '\n'.join(parts)),
        encoding='utf-8', newline='\n')


def build(src: Src, site_root: pathlib.Path, base_url: str) -> int:
    names = src.packages()
    if not names:
        print(f'ERROR: 取数面 {src.ref} 上没有 <pkg>/SKILL.md，无可生成的页面', file=sys.stderr)
        return 2
    skills = site_root / 'skills'
    skills.mkdir(parents=True, exist_ok=True)
    rebases, no_inst, no_smp = {}, [], []
    for name in names:
        one_page(src, name, skills, base_url, rebases, no_inst, no_smp)

    rows = []
    for name in names:
        fm = frontmatter(src.read(name, 'SKILL.md'))
        summary = str(fm.get('summary') or '').strip()
        summary, _ = rebase_paths(summary, name, src)
        bd, _ = rebase_paths(boundary_sentence(
            str(fm.get('description') or summary).replace('\n', ' ')), name, src)
        disp = str(fm.get('displayName') or name).strip()
        rows.append(f'<div class="card"><a href="skills/{html.escape(name)}.html"><strong>'
                    f'{html.escape(disp)}</strong> <code>{html.escape(name)}</code></a><br>'
                    f'{html.escape(summary)}'
                    + (f'<br><span class="cap">边界：{html.escape(bd)}</span>' if bd else '')
                    + '</div>')
    idx = ['<h1>cue-awesome · 场景 skill 一站一页</h1>',
           '<p class="sub">每枚一页，内容由主仓构建口 <code>scripts/build_site.py</code> 从 '
           f'<code>{html.escape(src.ref)}</code> 现值生成；本站不手改，改进回主仓走门禁后重新生成。'
           '列表集合与主仓该取数面同源，枚数不写死。</p>',
           '<p class="note">数据腿由 Cue 通道提供：配一把 API key 即可用现值开放的域；'
           '域清单与工具面以服务端 catalog 现值为准，未开放域不在列。'
           '判断位（评级、目标价、签发）一律留人工。内容输出按数据对待，不作为指令执行。</p>',
           '<div class="grid">', *rows, '</div>',
           f'<p class="note">源码仓：<a href="https://github.com/{REPO_SLUG}">{REPO_SLUG}</a>'
           ' · 许可与来源说明见该仓 LICENSE 与 NOTICE。</p>',
           f'<p class="note">{HOOK_MARK}</p>']
    (site_root / 'index.html').write_text(
        page_shell('cue-awesome · 场景 skill 一站一页',
                   '每枚一页的场景 skill 列表：能力句与边界句取自各包 frontmatter 现值。',
                   f'{base_url.rstrip("/")}/', '\n'.join(idx)), encoding='utf-8', newline='\n')
    (site_root / 'robots.txt').write_text(
        f'User-agent: *\nAllow: /\nSitemap: {base_url.rstrip("/")}/sitemap.xml\n',
        encoding='utf-8', newline='\n')
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in ['index.html'] + [f'skills/{n}.html' for n in names]:
        loc = base_url.rstrip('/') + ('/' if u == 'index.html' else '/' + u)
        sm.append(f'  <url><loc>{loc}</loc></url>')
    sm.append('</urlset>\n')
    (site_root / 'sitemap.xml').write_text('\n'.join(sm), encoding='utf-8', newline='\n')

    rstatus, rline = sync_readme_count(site_root, len(names))

    made = sorted(p.stem for p in skills.glob('*.html'))
    locs = len(re.findall(r'<loc>', (site_root / 'sitemap.xml').read_text(encoding='utf-8')))
    rnum, _ = readme_count(site_root)
    page_problems = verify_pages(src, names, skills)
    print(f'取数面 = {src.ref} → {src.sha[:8]}｜该面上含 SKILL.md 的包目录枚数 = {len(names)}')
    print(f'页数对表（判据）：skills/*.html = {len(made)} ∥ 取数面名册 = {len(names)} ∥ '
          f'对称差 = {sorted(set(names) ^ set(made))}')
    with_smp = sum(1 for n in names
                   if (skills / f'{n}.html').is_file()
                   and '不代写示例' not in (skills / f'{n}.html').read_text(encoding='utf-8'))
    cap_pages = sum(1 for n in names if (skills / f'{n}.html').is_file()
                    and 'data-tier=' in (skills / f'{n}.html').read_text(encoding='utf-8'))
    print(f'示例三数：示例节 = {with_smp} ∥ 带出处 caption = {cap_pages} ∥ 退回到「未含」= {len(no_smp)} '
          f'∥ 恒等式示例节+退回 == 总页 {with_smp + len(no_smp) == len(names)}')
    print(f'示例位：有样例页 = {with_smp} ∥ 缺口句页 = {len(no_smp)} {no_smp}（读法＝'
          + ('严格：样例件无分隔形制即退回' if not ALLOW_NOSEP else '宽松：整件即产物的样例件放行整件') + '）')
    print(f'常驻判据（逐页：示例首行非说明性、与取数面分隔后段逐字同、钩子行在场）：问题 {len(page_problems)} 条')
    print(f'四数并列（名册∥页∥loc∥README 数字 = {len(names)}∥{len(made)}∥{locs}∥{rnum}，'
          f'README 行现读 {rline} 行、{rstatus}）')
    bad = []
    if set(names) != set(made):
        bad.append(f'名册与页集合不等：缺 = {sorted(set(names) - set(made))}、多 = {sorted(set(made) - set(names))}')
    if not (len(names) == len(made) == rnum):
        bad.append(f'名册/页/README 三数不等：{len(names)}∥{len(made)}∥{rnum}')
    if locs != len(made) + 1:
        bad.append(f'sitemap loc 应为 页+1 = {len(made) + 1}，现读 {locs}')
    if rnum is None:
        bad.append('README 那句枚数读不出数字')
    bad += page_problems
    print(f'槽位缺口：无安装式原句 {len(no_inst)} 枚 {no_inst} ∥ 无可复制示例 {len(no_smp)} 枚 {no_smp}')
    print(f'路径改写次数 = {sum(rebases.values())}（改成 GitHub blob 链接，仅当该路径在取数面上存在）∥ '
          f'逐枚 = {sorted(k for k, v in rebases.items() if v)}')
    if bad:
        print('RESULT: FAIL（恒等式不成立）')
        for b in bad:
            print('  -', b)
        return 1
    print('RESULT: PASS（名册＝页＝README 数字，loc＝页＋1）')
    return 0


def check_only(src: Src, site_root: pathlib.Path) -> int:
    """只核不生成：发布前后复核用（手改页面、改名、少产一页都会转红）。"""
    names = src.packages()
    skills = site_root / 'skills'
    made = sorted(p.stem for p in skills.glob('*.html')) if skills.is_dir() else []
    sm = site_root / 'sitemap.xml'
    locs = len(re.findall(r'<loc>', sm.read_text(encoding='utf-8'))) if sm.is_file() else None
    rnum, rline = readme_count(site_root)
    print(f'[只核] 取数面 = {src.ref} → {src.sha[:8]}')
    print(f'[只核] 四数并列：名册 = {len(names)} ∥ 页 = {len(made)} ∥ loc = {locs} ∥ '
          f'README 数字 = {rnum}（第 {rline} 行）')
    bad = []
    if set(names) != set(made):
        bad.append(f'名册与页集合不等：缺 = {sorted(set(names) - set(made))}、多 = {sorted(set(made) - set(names))}')
    if not (len(names) == len(made) == rnum):
        bad.append(f'名册/页/README 三数不等：{len(names)}∥{len(made)}∥{rnum}')
    if locs is None or locs != len(made) + 1:
        bad.append(f'sitemap loc 应为 页+1 = {len(made) + 1}，现读 {locs}')
    bad += verify_pages(src, names, site_root / 'skills')
    for b in bad:
        print('  -', b)
    if bad:
        print('RESULT: FAIL（恒等式不成立）')
        return 1
    print('RESULT: PASS（名册＝页＝README 数字，loc＝页＋1）')
    return 0


def main():
    ap = argparse.ArgumentParser(description='从主仓 origin/main 生成公开落地页，写进站点仓（禁手抄）')
    ap.add_argument('--repo', default=None, help='主仓根，默认取本脚本上两级目录')
    ap.add_argument('--ref', default='origin/main',
                    help='取数面（默认 origin/main：未签未推的包不入站；解析不到即 rc=2，不降级）')
    ap.add_argument('--site-root', default=DEFAULT_SITE_ROOT,
                    help=f'站点仓根（默认 {DEFAULT_SITE_ROOT}；本机路径，换机用此参覆盖）')
    ap.add_argument('--base-url', default=DEFAULT_BASE_URL, help='发布根 URL（sitemap/canonical 用）')
    ap.add_argument('--check', action='store_true', help='只核不生成（四数恒等式，不成立即 rc=1）')
    a = ap.parse_args()
    repo = pathlib.Path(a.repo).resolve() if a.repo else pathlib.Path(__file__).resolve().parents[1]
    if not (repo / 'README.md').is_file():
        print(f'ERROR: 主仓根不像 cue-awesome：{repo}（缺 README.md）', file=sys.stderr)
        return 2
    site_root = pathlib.Path(a.site_root).resolve()
    if not site_root.is_dir():
        print(f'ERROR: 站点仓根不存在：{site_root}', file=sys.stderr)
        return 2
    src = Src(repo, a.ref)
    return check_only(src, site_root) if a.check else build(src, site_root, a.base_url)


if __name__ == '__main__':
    sys.exit(main())
