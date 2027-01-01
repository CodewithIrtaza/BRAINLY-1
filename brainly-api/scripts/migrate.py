#!/usr/bin/env python
"""Alembic migration wrapper."""

import os
import subprocess
import sys


def main():
    # Ensure we're in the brainly-api directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")

    args = sys.argv[1:] or ["upgrade", "head"]
    cmd = ["alembic"] + args

    try:
        result = subprocess.run(cmd, check=True)
        return result.returncode
    except subprocess.CalledProcessError as e:
        return e.returncode
    except FileNotFoundError:
        print("ERROR: alembic not found. Install with: pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
