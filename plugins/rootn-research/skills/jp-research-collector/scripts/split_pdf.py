#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""split_pdf.py - split a large PDF into page-range parts under a size limit (qpdf).

Used by the large-PDF fallback in common-rules section 9 (connector upload limit ~3.1MB).
Greedy: each part takes as many consecutive pages as fit under --max-mb.
Each part is written with qpdf lossless recompression (flate level 9, object streams).

Usage:
  python3 split_pdf.py <in.pdf> [--max-mb 3.0] [--out-dir DIR]

Output files: <stem>_part{N}of{M}_p{A}-{B}.pdf  (pages 1-based, inclusive)
stdout: one JSON line {ok, input, input_bytes, pages, max_bytes, parts:[{file, pages, bytes}],
        total_bytes, over_limit:[file...], error}
A single page larger than the limit becomes its own part and is listed in over_limit
(next step: text + source URL + manual upload request, common-rules section 9).
Measured (2026-12): image-heavy integrated reports shrink only 4-5% with qpdf, and splitting
duplicates shared resources, so the parts total about +20% (16.3MB -> 19.9MB / 8 parts).
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QPDF_OK = (0, 3)  # 3 = succeeded with warnings
WRITE_OPTS = ["--recompress-flate", "--compression-level=9", "--object-streams=generate"]


def npages(src):
    r = subprocess.run(["qpdf", "--show-npages", str(src)], capture_output=True, text=True)
    if r.returncode not in QPDF_OK:
        raise RuntimeError("qpdf --show-npages failed: " + (r.stderr or r.stdout).strip()[:300])
    return int(r.stdout.strip())


def extract(src, a, b, out):
    cmd = ["qpdf", str(src), "--pages", ".", "%d-%d" % (a, b), "--"] + WRITE_OPTS + [str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode not in QPDF_OK:
        raise RuntimeError("qpdf extract %d-%d failed: %s" % (a, b, (r.stderr or r.stdout).strip()[:300]))
    return out.stat().st_size


def plan_parts(n, size_of, max_bytes):
    """Greedy page ranges. size_of(a, b) -> bytes of pages a..b. Returns [(a, b, bytes)]."""
    parts = []
    a = 1
    while a <= n:
        s = size_of(a, a)
        if s > max_bytes:  # one page alone exceeds the limit
            parts.append((a, a, s))
            a += 1
            continue
        best_b, best_s = a, s
        # gallop: grow the range until it no longer fits
        step = 1
        hi = None
        while True:
            b = min(a + step, n)
            if b == best_b:
                break
            s = size_of(a, b)
            if s <= max_bytes:
                best_b, best_s = b, s
                if b == n:
                    break
                step *= 2
            else:
                hi = b
                break
        # binary search between best_b (fits) and hi (does not fit)
        if hi is not None:
            lo = best_b
            while hi - lo > 1:
                mid = (lo + hi) // 2
                s = size_of(a, mid)
                if s <= max_bytes:
                    lo, best_b, best_s = mid, mid, s
                else:
                    hi = mid
        parts.append((a, best_b, best_s))
        a = best_b + 1
    return parts


def main(argv=None):
    ap = argparse.ArgumentParser(description="Split a PDF into parts under a size limit (qpdf).")
    ap.add_argument("pdf")
    ap.add_argument("--max-mb", type=float, default=3.0, help="per-part limit in decimal MB (default 3.0)")
    ap.add_argument("--out-dir", default=None, help="default: same folder as the input")
    args = ap.parse_args(argv)

    src = Path(args.pdf).resolve()
    out_dir = Path(args.out_dir).resolve() if args.out_dir else src.parent
    max_bytes = int(args.max_mb * 1000 * 1000)  # decimal MB: 3.0 -> 3,000,000 B (verified upload 3,104,532 B)
    res = {"ok": False, "input": str(src), "max_bytes": max_bytes, "parts": [], "over_limit": []}
    if shutil.which("qpdf") is None:
        res["error"] = "qpdf not found"
        print(json.dumps(res, ensure_ascii=False))
        return 2
    tmp = Path(tempfile.mkdtemp(prefix="split_pdf_"))
    try:
        res["input_bytes"] = src.stat().st_size
        n = npages(src)
        res["pages"] = n

        def size_of(a, b):
            return extract(src, a, b, tmp / ("probe_%d_%d.pdf" % (a, b)))

        plan = plan_parts(n, size_of, max_bytes)
        out_dir.mkdir(parents=True, exist_ok=True)
        m = len(plan)
        for i, (a, b, _) in enumerate(plan, 1):
            name = "%s_part%dof%d_p%d-%d.pdf" % (src.stem, i, m, a, b)
            dest = out_dir / name
            probe = tmp / ("probe_%d_%d.pdf" % (a, b))
            shutil.move(str(probe), str(dest))
            size = dest.stat().st_size
            res["parts"].append({"file": str(dest), "pages": "%d-%d" % (a, b), "bytes": size})
            if size > max_bytes:
                res["over_limit"].append(str(dest))
        res["total_bytes"] = sum(p["bytes"] for p in res["parts"])
        res["ok"] = True
    except Exception as e:  # report and exit non-zero; partial parts are not written
        res["error"] = str(e)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps(res, ensure_ascii=False))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
