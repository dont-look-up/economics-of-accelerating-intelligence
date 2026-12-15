"""Preserve the historical publisher in the restored 0.1 tree only.

The old script assumes every chapter belongs to 0.1 and would silently
replace the current catalog and the immutable former edition's digests.
"""
if __name__ == '__main__':
    raise SystemExit('Draft 0.1 is frozen. Run python3 -B series/v02/navigation.py for the live index.')
