#!/usr/bin/env python3
"""Audit translated C literals: the Polish specifier sequence must be a
PREFIX of the English one (trailing drops only). A dropped/reordered
mid-string specifier shifts varargs -> wrong bindings or crashes."""
import re, subprocess, sys

ROOT = "cpython-3.15.3"
SPEC = re.compile(
    r"%(?P<pct>%)|"
    r"%(?P<flags>[-+ #0]*)(?P<w>\d*)(?:\.(?P<p>\d*))?"
    r"(?P<mod>hh|h|ll|l|q|L|z|t|j)?"
    r"(?P<conv>[diUouxXeEfgGcspACRS])"
)

def specs(s):
    out = []
    for m in SPEC.finditer(s):
        if m.group("pct"):
            continue
        out.append(m.group(0))
    return out

def literals_in(text):
    """String-literal fragments, in order (line-scoped, like the applier)."""
    out = []
    for line in text.splitlines():
        i, n = 0, len(line)
        while i < n:
            c = line[i]
            if c == '"':
                j = i + 1
                while j < n and line[j] != '"':
                    j += 2 if line[j] == "\\" else 1
                if j < n:
                    out.append(line[i + 1:j])
                    i = j + 1
                else:
                    i = j
            elif c == "'":
                i += 2  # char literal: skip
            elif c == "/" and i + 1 < n and line[i + 1] in "/*":
                break  # rest of line is comment
            else:
                i += 1
    return out

def main():
    files = subprocess.run(
        ["git", "diff", "HEAD", "--name-only", "--", f"{ROOT}/**/*.c", f"{ROOT}/**/*.h"],
        capture_output=True, text=True, check=True).stdout.split()
    bad = 0
    for f in files:
        old = subprocess.run(["git", "show", f"HEAD:{f}"],
                             capture_output=True, text=True, check=True).stdout
        new = open(f, encoding="utf-8").read()
        # per-hunk pairing: re-extract literals from diff hunk bodies
        diff = subprocess.run(["git", "diff", "-U0", "HEAD", "--", f],
                              capture_output=True, text=True, check=True).stdout
        hunks, cur_old, cur_new = [], [], []
        for line in diff.splitlines():
            if line.startswith("@@"):
                if cur_old or cur_new:
                    hunks.append((cur_old, cur_new))
                cur_old, cur_new = [], []
            elif line.startswith("-") and not line.startswith("---"):
                cur_old += literals_in(line[1:])
            elif line.startswith("+") and not line.startswith("+++"):
                cur_new += literals_in(line[1:])
        if cur_old or cur_new:
            hunks.append((cur_old, cur_new))
        for olds, news in hunks:
            if len(olds) != len(news):
                if olds or news:
                    print(f"{f}: hunk mismatch old={len(olds)} new={len(news)} "
                          f"{olds[:1]} | {news[:1]}")
                continue
            for o, nw in zip(olds, news):
                so, sn = specs(o), specs(nw)
                if sn and so[:len(sn)] != sn:
                    bad += 1
                    print(f"{f}: MISALIGNED\n  EN: {o!r}\n  PL: {nw!r}\n"
                          f"  EN spec: {so}\n  PL spec: {sn}")
                elif not sn and so and len(so) > 0:
                    # all specifiers dropped: safe only if args were dropped too
                    pass
    print(f"RAZEM naruszeń: {bad}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())