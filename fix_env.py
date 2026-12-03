#!/usr/bin/env python3
"""
fix_env.py — Clean git conflict markers from .env
══════════════════════════════════════════════════
Run this if you see errors like:
  python-dotenv could not parse statement starting at line 1

After a 'git stash pop' conflict, .env looks like:
  <<<<<<< Updated upstream
  KEY=placeholder_value
  =======
  KEY=your_real_value
  >>>>>>> Stashed changes

This script keeps YOUR real values (from the stash section) and
rewrites .env cleanly.
"""

import sys
import shutil
from datetime import datetime

ENV_PATH = ".env"


def fix_env(path=ENV_PATH, dry_run=False):
    with open(path) as f:
        lines = f.readlines()

    # Check if there are any conflict markers
    has_conflicts = any(
        l.startswith(("<<<<<<", "=======", ">>>>>>")) for l in lines
    )
    if not has_conflicts:
        print("✅  No conflict markers found in .env — nothing to do.")
        return True

    # Count conflict markers
    markers = [i + 1 for i, l in enumerate(lines)
               if l.startswith(("<<<<<<", "=======", ">>>>>>"))]
    print(f"⚠️   Found conflict markers at lines: {markers}")

    # Parse: collect values from each section
    # Structure after 'git stash pop':
    #   <<<<<<< Updated upstream  — their version (origin/main placeholders)
    #   KEY=placeholder
    #   =======                   — separator
    #   KEY=your_real_key         — your stashed version (real keys)
    #   >>>>>>> Stashed changes

    section = "pre"   # pre | ours | theirs | post
    ours   = {}       # placeholder values (origin/main)
    theirs = {}       # stashed values (your real keys)
    outside = {}      # lines outside any conflict block

    for line in lines:
        stripped = line.rstrip()
        if stripped.startswith("<<<<<<<"):
            section = "ours"
        elif stripped.startswith("=======") and section == "ours":
            section = "theirs"
        elif stripped.startswith(">>>>>>>") and section == "theirs":
            section = "post"
        else:
            if "=" in stripped and not stripped.startswith("#"):
                key, _, val = stripped.partition("=")
                key = key.strip()
                val = val.strip()
                if section == "ours":
                    ours[key] = val
                elif section == "theirs":
                    theirs[key] = val
                elif section in ("pre", "post"):
                    outside[key] = val

    # Merge: theirs (stash = real keys) wins over ours (placeholder)
    # outside lines are kept as-is unless overridden by theirs
    merged = {**outside, **ours, **theirs}  # theirs has highest priority

    if not merged:
        print("❌  Could not parse any KEY=VALUE pairs — aborting.")
        return False

    if dry_run:
        print("\nDry run — would write:")
        for k, v in merged.items():
            masked = v[:4] + "..." + v[-4:] if len(v) > 12 else "***"
            print(f"  {k}={masked}")
        return True

    # Backup original
    backup = path + ".bak." + datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy2(path, backup)
    print(f"📦  Backed up original to: {backup}")

    # Write clean file
    with open(path, "w") as f:
        for k, v in merged.items():
            f.write(f"{k}={v}\n")

    print(f"✅  Fixed .env — {len(merged)} keys written:")
    for k, v in merged.items():
        # Show first 4 chars of value to confirm it looks real
        preview = v[:6] + "…" if len(v) > 6 else v
        print(f"     {k}={preview}")

    print("\n▶  Now run:  python3 orchestrator.py --test")
    return True


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv or "-n" in sys.argv
    if dry:
        print("Dry run mode — no changes will be written.\n")
    success = fix_env(dry_run=dry)
    sys.exit(0 if success else 1)
