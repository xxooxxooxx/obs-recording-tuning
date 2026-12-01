#!/usr/bin/env python3
"""Structural self-check for the obs-recording-tuning skill.

Validates structure and cross-file consistency only. It cannot prove behaviour:
for that, run the scenario comparison in `references/verify.md`.

Usage:
    python scripts/check.py

Exit code 0 = all checks passed, 1 = at least one failure.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "SKILL.md"
REFS = ROOT / "references"
CJK = re.compile("[\u4e00-\u9fff]")

results = []


def check(name, ok, detail=""):
    results.append((bool(ok), name, detail))


def read(path):
    return path.read_text(encoding="utf-8")


def main():
    if not SKILL.is_file():
        print(f"SKILL.md not found at {SKILL}")
        return 1
    if not REFS.is_dir():
        print(f"references/ not found at {REFS}")
        return 1

    skill = read(SKILL)
    params = read(REFS / "parameters.md")
    diag = read(REFS / "diagnosis.md")
    ver = read(REFS / "verify.md")

    # 1. frontmatter -------------------------------------------------------
    fm_match = re.match(r"^---\n(.*?)\n---\n", skill, re.S)
    fm = fm_match.group(1) if fm_match else ""
    check("frontmatter block present", fm)

    name_m = re.search(r"^name:\s*(\S+)$", fm, re.M)
    desc_m = re.search(r"^description:\s*(.+)$", fm, re.M)
    check("name field present", name_m)
    check("description field present", desc_m)

    if name_m:
        name = name_m.group(1)
        check("name matches ^[a-z0-9]+(-[a-z0-9]+)*$",
              re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name), name)
        check("name <= 64 chars", len(name) <= 64, name)
        check("directory name equals skill name", ROOT.name == name, name)

    if desc_m:
        desc_text = desc_m.group(1).strip()
        check("description <= 1024 chars", len(desc_text) <= 1024,
              str(len(desc_text)))
    else:
        desc_text = ""

    # 2. reference wiring --------------------------------------------------
    pg = read(REFS / "profile-generation.md")
    linked = set(re.findall(r"references/([a-z-]+\.md)", skill))
    on_disk = {p.name for p in REFS.glob("*.md")}
    check("all linked references exist", linked <= on_disk, str(sorted(linked)))
    check("no orphan reference files", on_disk <= linked,
          str(sorted(on_disk - linked)))

    # 3. profile / color-format pairing ------------------------------------
    pairs_found = set()
    for block in re.findall(r"```\n(.*?)```", params, re.S):
        prof = re.search(r"^Profile\s+(\w+)", block, re.M)
        fmt = re.search(r"^Color fmt\s+(\w+)", block, re.M)
        if prof and fmt:
            pairs_found.add((fmt.group(1), prof.group(1)))
    expected_pairs = {("I444", "high444"), ("NV12", "high")}
    check("profile/color-format pairs are valid", pairs_found <= expected_pairs,
          str(sorted(pairs_found)))
    check("high444-for-I444 rule stated",
          "`high444` is the only valid profile for `I444`" in params)
    check("consumer NVENC is marked 4:2:0 only",
          "No consumer NVENC variant supports 4:4:4" in params)
    check("SKILL.md gates profile writes behind four preconditions",
          "four preconditions" in skill and "refusal" in skill)
    check("profile-generation.md refuses when OBS is running",
          'tasklist /FI "IMAGENAME eq obs64.exe"' in pg)
    check("profile-generation.md refuses to overwrite",
          "no overwrite path" in pg)
    check("profile-generation.md requires copying a template",
          "Copy-Item $src $dst -Recurse" in pg)
    check("profile-generation.md forbids invented encoder keys",
          "Do not invent keys" in pg)
    check("profile-generation.md keeps I444 on x264 only",
          "`obs_x264` only" in pg)
    check("profile-generation.md protects the global configs",
          "`global.ini`, `user.ini`, `basic/scenes/`" in pg)
    check("diagnosis.md has a screen-content upstream branch",
          "Subpixel antialiasing" in diag and "Font size" in diag)
    check("verbatim zh-CN label table present",
          "多次编码模式" in params and "调优" in params and "色彩格式" in params)
    check("label table names the paraphrases to avoid",
          "调谐" in params and "多重采样" in params)
    check("output contract quotes the label table, not a paraphrase",
          "Never translate or paraphrase it" in skill)

    # 3b. output contract --------------------------------------------------
    check("SKILL.md defines an output contract", "## Output contract" in skill)
    check("output contract requires a walkthrough, not a diff table",
          "walkthrough" in skill and "not a diff table" in skill)
    check("output contract groups changes by OBS panel",
          "Panel groups" in skill)
    check("output contract requires the on-screen label",
          "on-screen label" in skill)
    check("output contract requires restart flags", "Restart flags" in skill)
    check("output contract requires an unchanged list",
          "Unchanged list" in skill)
    check("output contract forbids inventing current values",
          "Never invent it" in skill)
    check("output contract collapses to upstream causes",
          "collapse to the upstream checks" in skill)
    check("output contract forbids instructing absent UI values",
          "Never instruct a value the user's build does not offer" in skill)
    check("multipass documents the missing-Disabled fallback",
          "expose no `Disabled`" in params)

    # 4. quality-number coverage ------------------------------------------
    eq_match = re.search(r"\|\s*AV1 \(CQP\).*?(?=\n\n)", params, re.S)
    check("equivalence table present", eq_match)
    if eq_match:
        rows = [r for r in eq_match.group(0).splitlines()
                if r.startswith("|") and "---" not in r][1:]
        cols = {"av1": set(), "hevc": set(), "h264": set(), "crf": set()}
        for row in rows:
            cells = [c.strip() for c in row.strip("|").split("|")]
            if len(cells) >= 4:
                cols["av1"].add(cells[0])
                cols["hevc"].add(cells[1])
                cols["h264"].add(cells[2])
                cols["crf"].add(cells[3])
        # every AV1 value recommended in SKILL.md must be mappable
        for value in ("18", "24", "26", "28"):
            check(f"AV1 CQP {value} mappable in equivalence table",
                  value in cols["av1"], str(sorted(cols["av1"])))
        for value in ("11", "19"):
            check(f"H.264 QP {value} mappable in equivalence table",
                  value in cols["h264"], str(sorted(cols["h264"])))
        check("HEVC 20-22 range covered",
              any(v in cols["hevc"] for v in ("20", "21", "22")),
              str(sorted(cols["hevc"])))

    # 5. parameter block consistency --------------------------------------
    known_labels = {"Encoder", "Rate ctrl", "CQ level", "Preset", "Tuning",
                    "Look-ahead", "B-frames", "Color fmt", "Color space",
                    "Color range", "Multipass", "Keyframe", "Container", "CRF",
                    "Profile"}
    unknown = set()
    for block in re.findall(r"```\n(.*?)```", params, re.S):
        for line in block.splitlines():
            if "|" in line or not line.strip():
                continue
            label = line.split("  ")[0].strip()
            if re.match(r"^[A-Za-z][A-Za-z\- ]{2,12}$", label) and label not in known_labels:
                unknown.add(label)
    check("no unknown parameter labels", not unknown, str(sorted(unknown)))

    for block in re.findall(r"```\n(.*?)```", params, re.S):
        if "Encoder" not in block:
            continue
        offsets = set()
        for line in block.splitlines():
            m = re.match(r"^([A-Za-z][A-Za-z\- ]*?)(\s{2,})\S", line)
            if m and "|" not in line:
                offsets.add(len(m.group(1)) + len(m.group(2)))
        check("parameter columns aligned", len(offsets) <= 1, str(sorted(offsets)))

    # 6. settings path table ----------------------------------------------
    tbl_match = re.search(r"\| Setting \| Path \(default UI\).*?(?=\n\n)", params, re.S)
    check("settings path table present", tbl_match)
    if tbl_match:
        rows = [r for r in tbl_match.group(0).splitlines() if r.startswith("|")]
        data = [r for r in rows if "---" not in r][1:]
        counts = {len(r.strip("|").split("|")) for r in data}
        check("every path row has 4 cells", counts == {4}, str(counts))
        check("every path row has a zh-CN path",
              all(len([c for c in r.strip("|").split("|") if CJK.search(c)]) >= 1
                  for r in data))
        check("paths use arrow separator",
              tbl_match.group(0).count("→") >= len(data))

    # 7. CJK locality ------------------------------------------------------
    for path in (SKILL, REFS / "diagnosis.md", REFS / "verify.md",
                 REFS / "profile-generation.md"):
        hits = [i for i, line in enumerate(read(path).splitlines(), 1)
                if CJK.search(line)]
        check(f"{path.name} is free of CJK", not hits, str(hits))

    param_lines = params.splitlines()
    sec_start, sec_end = None, len(param_lines)
    for i, line in enumerate(param_lines, 1):
        if line.startswith("## 6. OBS settings paths"):
            sec_start = i
        elif sec_start is not None and line.startswith("## "):
            sec_end = i
            break
    cjk_lines = [i for i, line in enumerate(param_lines, 1) if CJK.search(line)]
    check("parameters.md CJK confined to the settings-path section",
          sec_start is not None and all(sec_start <= i < sec_end for i in cjk_lines),
          str(cjk_lines))

    # 8. description routing coverage -------------------------------------
    lowered = desc_text.lower()
    coverage = {
        "gameplay recording": ["gameplay"],
        "screen/teaching recording": ["screen", "teaching"],
        "NVENC vs x264 choice": ["nvenc", "x264"],
        "blurry text symptom": ["blurry", "text"],
        "file size concern": ["size"],
    }
    for label, keys in coverage.items():
        check(f"description covers {label}", any(k in lowered for k in keys),
              str(keys))
    for excluded in ("stream", "export", "audio"):
        check(f"description excludes {excluded}", excluded in lowered)

    # 9. behaviour scenarios documented -----------------------------------
    positive = ["Recording gameplay, UI text looks blurry",
                "Recording a programming tutorial",
                "AV1 CQP 18",
                "game tutorial"]
    for scenario in positive:
        check(f"verify.md documents scenario: {scenario[:38]}", scenario in ver)
    for negative in ("Twitch stream", "export my edited video", "audio is echoing"):
        check(f"verify.md documents near-miss: {negative}", negative in ver)

    # 10. internal links ---------------------------------------------------
    for label, body in (("parameters.md", params), ("diagnosis.md", diag),
                        ("verify.md", ver), ("profile-generation.md", pg)):
        for target in set(re.findall(r"`([a-z-]+\.md)`", body)):
            check(f"{label} -> {target} exists", (REFS / target).is_file())

    # report ---------------------------------------------------------------
    failures = [r for r in results if not r[0]]
    print(f"{len(results)} checks, {len(results) - len(failures)} passed, "
          f"{len(failures)} failed\n")
    for ok, label, detail in results:
        line = f"[{'PASS' if ok else 'FAIL'}] {label}"
        if detail and not ok:
            line += f"  ({detail})"
        print(line)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
