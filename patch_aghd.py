#!/usr/bin/env python3
"""Inject AGHD_ANTI_RATELIMIT fallback into update_core.sh (idempotent).

When api.github.com is rate-limited, fall back to the releases/latest
redirect which is not subject to the anonymous API rate limit.
"""
import sys

MARKER = "AGHD_ANTI_RATELIMIT"
PATCH = """
\t# AGHD_ANTI_RATELIMIT: API 限流时降级用 releases/latest 重定向拿版本号
\tif [ -z "${latest_ver}" ]; then
\t\techo "API 检查受限，尝试备用方式..." >&2
\t\tlatest_ver="$(curl -k -sS -I -L --max-time 20 https://github.com/AdguardTeam/AdGuardHome/releases/latest 2>/dev/null | grep -oE "releases/tag/v[0-9.]+" | head -1 | sed "s#.*tag/##")"
\tfi
"""

def main(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    if MARKER in text:
        print("patch already applied, skip")
        return
    lines = text.splitlines(keepends=True)
    target = None
    for i, line in enumerate(lines):
        if 'latest_ver=' in line and 'api_result' in line and 'tag_name' in line:
            target = i
            break
    if target is None:
        raise SystemExit("ERROR: could not locate latest_ver extraction line")
    lines.insert(target + 1, PATCH)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("patch applied after line %d" % (target + 1))

if __name__ == "__main__":
    main(sys.argv[1])
