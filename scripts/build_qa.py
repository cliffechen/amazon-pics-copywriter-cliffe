#!/usr/bin/env python3
"""Build the product Q&A deliverable (A+ Q&A module) as one Markdown file.

Usage: python3 build_qa.py qa_copy.json "工作区/文案输出/{产品}_A+QA文案_v1_20261231.md"

JSON structure and writing rules: references/aplus-qa.md. Rows come in pairs, slot "问 N" / "答 N";
a group whose name starts with 备用 holds the backup pairs. The same JSON goes through scan_copy.py.
The file name gets a generation timestamp unless it already ends with a date or a full stamp.

FLAG (exit code 1, the file is still written):
  - a question without an answer or the reverse, or a duplicate number
  - question over 120 characters, answer over 250
  - fewer than 10 main pairs or fewer than 2 backup pairs; more than 5 pairs in one module
  - a claim asterisk but no FDA disclaimer row
WARN: meta.keywords is empty
"""
import argparse
import json
import os
import re
import sys

from build_md import DATE_RE, claim_stars, fix_text, is_fda, table
from build_xlsx import STAMP_RE, stamped

MAX_Q, MAX_A, MAX_PER_MODULE, MIN_MAIN, MIN_BACKUP = 120, 250, 5, 10, 2
GEO = ["**第一句尽量直接回答：** AI 只摘一句，也能答上问题。",
       "**每条单独成立：** 写全成分名、含量和来源，不靠上下文。",
       "**数字全文一致：** 和成分表、图片文案相同。",
       "**问句用买家的说法：** 按搜索词、评论和常见提问来写。",
       "**不适合的人也写清楚：** 减少误买，也让 AI 能准确判断适合谁。"]
SLOT = re.compile(r"^(问|答)\s*(\d+)$")


def build(data):
    meta, rows, flags = data.get("meta") or {}, data.get("rows") or [], []
    pairs, fda = {}, None
    for r in rows:
        if is_fda(r):
            fda = fda or r["copy"].strip()
            continue
        m = SLOT.match((r.get("slot") or "").strip())
        if not m:
            flags.append(f"{r.get('id')}: slot must be 问 N or 答 N, got {r.get('slot')!r}")
            continue
        pair = pairs.setdefault(int(m[2]), {})
        if m[1] in pair:
            flags.append(f"第 {m[2]} 条: duplicate {m[1]}")
        pair[m[1]] = r
    modules, claims = {}, []
    for n in sorted(pairs):
        q, a = pairs[n].get("问"), pairs[n].get("答")
        if not (q and a and (q.get("copy") or "").strip() and (a.get("copy") or "").strip()):
            flags.append(f"第 {n} 条: question or answer is missing")
            continue
        if q.get("group") != a.get("group"):
            flags.append(f"第 {n} 条: question and answer are in different groups")
        for r, limit, name in ((q, MAX_Q, "question"), (a, MAX_A, "answer")):
            if len(r["copy"].strip()) > limit:
                flags.append(f"第 {n} 条: {name} is {len(r['copy'].strip())} chars (>{limit})")
        if claim_stars(q["copy"])[0] or claim_stars(a["copy"])[0]:
            claims.append(n)
        modules.setdefault(q.get("group") or "模块 1", []).append((n, q, a))
    main = {g: v for g, v in modules.items() if not g.startswith("备用")}
    n_main = sum(map(len, main.values()))
    n_backup = sum(map(len, modules.values())) - n_main
    if n_main < MIN_MAIN:
        flags.append(f"only {n_main} main Q&A pairs (need {MIN_MAIN})")
    if n_backup < MIN_BACKUP:
        flags.append(f"only {n_backup} backup Q&A pairs (need {MIN_BACKUP})")
    for g, v in main.items():
        if len(v) > MAX_PER_MODULE:
            flags.append(f"{g}: {len(v)} pairs (max {MAX_PER_MODULE} per module)")
    if claims and not fda:
        flags.append(f"claim asterisk in 第 {claims} 条 but no FDA disclaimer row")

    split = "、".join(f"{g.split('｜')[0]}：{len(v)} 条" for g, v in main.items())
    head = f"{n_main + n_backup} 条：主推 {n_main} 条（{split}）+ 备用 {n_backup} 条"
    out = [f"# {meta.get('title') or 'A+ QA 文案'}", "",
           " · ".join(x for x in (meta.get("subtitle"), head) if x), "",
           f"- 按每个 QA 模块最多 {MAX_PER_MODULE} 条、问题 ≤{MAX_Q} 字符、答案 ≤{MAX_A} 字符来写（含空格和标点）。上传时以后台编辑器显示的限制为准。",
           "- 如果只能放一个 QA 模块，用模块 1。"]
    if claims:
        out.append(f"- 句尾的 \\* 要一起填进后台。第 {'、'.join(map(str, claims))} 条写了功效，需要配下面的 FDA 声明。")
    out += [f"- {t}" for t in (meta.get("decisions") or []) + (meta.get("notes") or [])]
    out.append("")
    if claims and fda:
        out += ["```text", fda, "```", ""]
    for g, items in modules.items():
        out += [f"## {g}", ""]
        for n, q, a in items:
            qt, at = q["copy"].strip(), a["copy"].strip()
            out += [f"### {n}. {q.get('zh') or qt}", "", "问：", "", "```text", qt, "```", "",
                    "答：", "", "```text", at, "```", "", f"- **中文：** {a.get('zh') or '—'}"]
            if a.get("note") or q.get("note"):
                out.append(f"- **关键词：** {a.get('note') or q.get('note')}")
            out += [f"- **字符数：** 问 {len(qt)}，答 {len(at)}", ""]

    keywords, skipped = meta.get("keywords") or [], meta.get("keywords_skipped") or []
    if keywords or skipped:
        month = meta.get("keyword_month")
        out += ["## 关键词怎么放的", ""]
        if keywords:
            out += table(keywords, [("keyword", "关键词"), ("volume", f"月搜索（{month}）" if month else "月搜索"),
                                    ("placed", "放在")])
        source = meta.get("keyword_source")
        out += [f"其余关键词没有搜索量数据，是按买家提问方式选的。{f'数据来自{source}。' if source else ''}", ""]
        if skipped:
            out += ["没有放的词：", ""] + [f"- {k}" for k in skipped] + [""]
    out += ["## GEO 是怎么做的", ""] + [f"- {t}" for t in meta.get("geo") or GEO]
    out += ["", "亚马逊没有公布 AI 购物助手怎样取用 A+ 内容，以上是按通用做法写的，不能保证被引用。", ""]
    confirm = data.get("issues") or []
    if confirm:
        out += ["## 上传前要确认的", ""] + [f"- **{i.get('location') or '全部'}：** {fix_text(i)}" for i in confirm] + [""]
    return "\n".join(out).rstrip() + "\n", flags, [] if keywords else ["meta.keywords is empty"], n_main, n_backup


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("out")
    a = ap.parse_args()
    root, ext = os.path.splitext(a.out)
    path = root + (ext or ".md")
    if not (DATE_RE.search(root) or STAMP_RE.search(root)):
        path = stamped(path)
    with open(a.json, encoding="utf-8") as fh:
        text, flags, warns, n_main, n_backup = build(json.load(fh))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"saved {path}  main={n_main}  backup={n_backup}")
    for f in flags:
        print("FLAG ", f)
    for w in warns:
        print("WARN ", w)
    if not flags:
        print("OK: no FLAG items")
    sys.exit(1 if flags else 0)


if __name__ == "__main__":
    main()
