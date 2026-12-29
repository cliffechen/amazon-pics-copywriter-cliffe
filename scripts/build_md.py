#!/usr/bin/env python3
"""Build the image copy deliverable as one Markdown file (the default deliverable) from copy.json.

Usage: python3 build_md.py copy.json "工作区/文案输出/{产品}_图片文案_v1.md" [--records]

Uses the same copy.json as build_xlsx.py (structure documented there). The file name gets the same
generation timestamp unless it already ends with a date (_YYYYMMDD) or a full stamp.

One table per image: 位置 | 英文文案 | 备选 | 中文 (+ 备注 when a row has a "note"). Empty columns are left out.
What goes where:
  meta.title / subtitle        -> H1 and the line under it
  meta.decisions / notes       -> bullets at the top
  rows[].group                 -> one "###" block per image, in file order
  rows[].section               -> optional "##" heading (副图 / A+ / 品牌故事); guessed from the group name if missing
  rows[].kind == "label"       -> verbatim label text, printed as a code block instead of a table row
  rows whose copy is the FDA disclaimer -> "FDA 声明" bullet: placeholder starting with "（无" = 新增,
                                  any other placeholder, e.g. （图上已有） = 保留, empty placeholder = 这张要有
  rows whose id starts with ALT -> "Alt 文本" bullet
  issues[]                     -> "改图" bullet of its image: matched by issues[].group, then by page, then by
                                  location starting with the image name; the rest go to 其他要改的.
                                  priority 确认 goes to 上传前要确认的
  marketing / explainers / excipients -> extra sections, only when present in the JSON (the user asked for them)
  hooks / sweeps / facts       -> working records: printed only with --records (they always stay in copy.json)

Checks (FLAG = exit code 1, the file is still written):
  - an image with a claim asterisk but no FDA disclaimer row, or a disclaimer row but no claim
    (rows whose slot contains 不上图 or 瓶标 are ignored)
  - alt text over 100 characters
"""
import argparse
import json
import os
import re
import sys

from build_xlsx import STAMP_RE, stamped

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FDA_MARK = "not been evaluated by the food and drug administration"
DATE_RE = re.compile(r"_\d{8}$")
SECTIONS = [(re.compile(r"^(主图|副图)"), "副图"), (re.compile(r"^(A\+|M-?\d)", re.I), "A+"),
            (re.compile(r"^(品牌故事|brand)", re.I), "品牌故事")]
EXTRAS = [  # (JSON key, heading, columns)
    ("marketing", "营销话术", [("copy", "英文话术"), ("alt", "备选"), ("zh", "中文"), ("placement", "建议位置"),
                           ("negative_read", "反读（不上图）"), ("risk", "风险")]),
    ("explainers", "成分科普", [("question", "问题"), ("on_image", "图上短版"), ("essence", "一句话本质"),
                            ("analogy", "类比"), ("detail", "展开"), ("zh", "中文"), ("source", "依据（不上图）")]),
    ("excipients", "辅料与剂型", [("angle", "角度"), ("headline", "标题"), ("subheadline", "副标题"),
                             ("points", "支撑卖点"), ("zh", "中文"), ("risk", "风险")]),
    ("hooks", "钩子矩阵", [("segment", "人群"), ("motivation", "动机"), ("evidence", "证据"), ("treatment", "写法"),
                       ("visual", "画面负责"), ("headline", "标题负责"), ("used_in", "用在")]),
    ("sweeps", "检查记录", [("location", "位置"), ("old", "旧文案"), ("failed", "没过哪一关"), ("problem", "问题"),
                        ("new", "新文案")]),
]
RECORDS = {"hooks", "sweeps"}


def claim_stars(s):
    """Indexes of claim asterisks in s, skipping **bold** and *accent* markup."""
    out, i, bold, accent, markup = [], 0, False, False, False
    while i < len(s):
        if s[i] != "*":
            i += 1
            continue
        opens = i == 0 or s[i - 1].isspace()
        if s.startswith("**", i) and not accent:
            if bold:
                bold, i = False, i + 2
                continue
            if opens and i + 2 < len(s) and not s[i + 2].isspace():
                bold, markup, i = True, True, i + 2
                continue
        if accent:
            accent = False
        elif opens and i + 1 < len(s) and not s[i + 1].isspace():
            accent = markup = True
        else:
            out.append(i)
        i += 1
    return out, markup


def cell(s):
    """One table cell. Claim asterisks are escaped when Markdown could read them as italics and hide them."""
    s = str(s or "").strip()
    if not s or s == "—":
        return "—"
    stars, markup = claim_stars(s)
    if len(stars) > 1 or (stars and markup):
        s = "".join("\\*" if i in stars else c for i, c in enumerate(s))
    return s.replace("|", "\\|").replace("\n", "<br>")


def table(items, cols):
    cols = [c for c in cols if any(str(it.get(c[0]) or "").strip() not in ("", "—") for it in items)]
    out = ["| " + " | ".join(n for _, n in cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(cell(it.get(k)) for k, _ in cols) + " |" for it in items]
    return out + [""]


def is_fda(row):
    return FDA_MARK in (row.get("copy") or "").lower()


def is_alt(row):
    return str(row.get("id", "")).upper().startswith("ALT")


def section_of(row):
    if row.get("section"):
        return row["section"]
    for pat, name in SECTIONS:
        if pat.search(row.get("group") or ""):
            return name
    return None


def fix_text(issue):
    fix, problem = (issue.get("fix") or "").strip().rstrip("。；"), (issue.get("problem") or "").strip().rstrip("。")
    if fix and problem:
        return f"{fix}（{problem}）"
    return fix or problem


def owner(issue, groups):
    """Image an issue belongs to, or None."""
    if issue.get("group") in groups:
        return issue["group"]
    if issue.get("page") is not None:
        for g, rows in groups.items():
            if any(r.get("page") == issue["page"] for r in rows):
                return g
    loc = (issue.get("location") or "").replace(" ", "")
    # longest name first, so 副图10 is not taken for 副图1
    names = sorted(((re.split(r"[｜|]", g)[0].replace(" ", ""), g) for g in groups), key=lambda x: -len(x[0]))
    for name, g in names:
        if name and loc.startswith(name) and not loc[len(name):len(name) + 1].isdigit():
            return g
    return None


def image_block(group, rows, issues, flags):
    out = [f"### {group}", ""]
    label = [r for r in rows if r.get("kind") == "label"]
    fda = [r for r in rows if is_fda(r)]
    alts = [r for r in rows if is_alt(r)]
    body = [r for r in rows if r not in label and r not in fda and r not in alts]
    for r in label:
        out += [f"{r.get('slot') or '标签'}（逐字按实物标签核对）：", "", "```text", (r.get("copy") or "").strip(), "```", ""]
    if body:
        out += table(body, [("slot", "位置"), ("copy", "英文文案"), ("alt", "备选"), ("zh", "中文"), ("note", "备注")])
    claims = [r.get("id", "?") for r in body if not re.search("不上图|瓶标", r.get("slot") or "")
              and claim_stars(r.get("copy") or "")[0]]
    if claims and not fda:
        flags.append(f"{group}: claim asterisk in {claims} but no FDA disclaimer row")
    if fda and not claims:
        flags.append(f"{group}: FDA disclaimer row but no claim asterisk")
    tail = []
    if fda:
        ph = (fda[0].get("placeholder") or "").strip()
        state = "图上没有，要新增" if ph.startswith("（无") else "图上已有，保留" if ph else "这张要有，用开头那段原文"
        tail.append(f"- **FDA 声明：** {state}")
    for r in alts:
        text = (r.get("copy") or "").strip()
        if len(text) > 100:
            flags.append(f"{r.get('id')}: alt text is {len(text)} chars (>100)")
        tail.append(f"- **Alt 文本：** {text}")
    if issues:
        tail.append(f"- **改图：** {'；'.join(fix_text(i) for i in issues)}")
    return out + tail + ([""] if tail else [])


def build(data, records=False):
    meta, rows, flags = data.get("meta") or {}, data.get("rows") or [], []
    groups = {}
    for r in rows:
        groups.setdefault(r.get("group") or "未分组", []).append(r)
    by_group, other, confirm = {}, [], []
    for issue in data.get("issues") or []:
        g = owner(issue, groups)
        if issue.get("priority") == "确认":
            confirm.append(issue)
        elif g:
            by_group.setdefault(g, []).append(issue)
        else:
            other.append(issue)

    out = [f"# {meta.get('title') or '图片文案'}", ""]
    if meta.get("subtitle"):
        out += [meta["subtitle"], ""]
    out += [f"- {t.lstrip('·- ')}" for t in (meta.get("decisions") or []) + (meta.get("notes") or [])]
    out.append("- 表里的换行就是图上的换行。句尾的 * 要一起上图。")
    fda = next((r["copy"] for r in rows if is_fda(r)), None)
    if fda:
        out += ["- 标了“FDA 声明”的图，都用下面这段原文：", "", "```text", fda.strip(), "```"]
    out.append("")

    current = None
    for g, items in groups.items():
        sec = section_of(items[0])
        if sec and sec != current:
            out += [f"## {sec}", ""]
        current = sec or current
        out += image_block(g, items, by_group.get(g, []), flags)

    for title, items in (("其他要改的", other), ("上传前要确认的", confirm)):
        if items:
            out += [f"## {title}", ""] + [f"- **{i.get('location') or '全组'}：** {fix_text(i)}" for i in items] + [""]
    for key, title, cols in EXTRAS:
        items = [] if key in RECORDS and not records else data.get(key) or []
        if key == "excipients":
            items = (items or {}).get("items") or []
        if items:
            out += [f"## {title}", ""] + table(items, cols)
    if records and data.get("facts"):
        out += ["## 事实依据", ""] + table(data["facts"], [("id", "编号"), ("fact", "事实"), ("source", "出处"), ("note", "说明")])
    return "\n".join(out).rstrip() + "\n", flags, len(groups)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("out")
    ap.add_argument("--records", action="store_true", help="also print the hook matrix, check record and fact table")
    a = ap.parse_args()
    root, ext = os.path.splitext(a.out)
    path = root + (ext or ".md")
    if not (DATE_RE.search(root) or STAMP_RE.search(root)):
        path = stamped(path)
    with open(a.json, encoding="utf-8") as fh:
        text, flags, n = build(json.load(fh), a.records)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"saved {path}  images={n}  chars={len(text)}")
    for f in flags:
        print("FLAG ", f)
    if not flags:
        print("OK: every image with a claim has an FDA disclaimer")
    sys.exit(1 if flags else 0)


if __name__ == "__main__":
    main()
