#!/usr/bin/env python3
"""إنشاء مجلد coach-data ونسخ القوالب — بدون ما يدهس ملفات موجودة."""
import shutil, sys
from pathlib import Path

FILES = {
    "athlete-profile.md":   "athlete-profile.md",
    "exercise-screening.md": "exercise-screening.md",
    "training-log.md":      "training-log.md",
    "nutrition.md":         "nutrition-profile.md",
    "programme.md":         "programme-template.md",
    "checkins.md":          "checkin-template.md",
}

def main():
    assets = Path(__file__).resolve().parent.parent / "assets"
    dest = Path.cwd() / "coach-data"
    dest.mkdir(exist_ok=True)
    created, skipped = [], []
    for target, source in FILES.items():
        src, dst = assets / source, dest / target
        if dst.exists():
            skipped.append(target); continue
        if not src.exists():
            print(f"  ! قالب مفقود: {source}"); continue
        shutil.copy2(src, dst); created.append(target)

    print(f"\nمجلد الذاكرة: {dest}")
    for f in created: print(f"  + {f}")
    for f in skipped: print(f"  = {f} (موجود — ما انلمس)")
    print("\nالخطوة الجاية: املأ athlete-profile.md بالمرحلة ١.\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
