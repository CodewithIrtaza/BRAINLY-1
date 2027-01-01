#!/usr/bin/env python
"""Live check for Resend Email."""

import os
import sys

import resend


def main():
    api_key = os.getenv("RESEND_API_KEY")
    if not api_key:
        print("SKIP: RESEND_API_KEY not set")
        return 0

    resend.api_key = api_key
    try:
        domains = resend.Domains.list()
        assert "data" in domains
        print(f"OK: GET /domains ({len(domains['data'])} domains)")
        return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
