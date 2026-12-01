"""Tiny test runner so tasks need no pytest. Each test.py calls run(globals())."""
import sys
import traceback
from pathlib import Path


def raises(exc, func, *args, **kwargs):
    try:
        func(*args, **kwargs)
    except exc:
        return True
    except Exception:
        return False
    return False


def run(namespace):
    tests = [(name, fn) for name, fn in namespace.items() if name.startswith("test_") and callable(fn)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"  pass  {name}")
        except Exception as error:
            failed += 1
            print(f"  FAIL  {name}")
            # Where it failed: the line of the check, and the line in your own file if the error came from there.
            for frame in traceback.extract_tb(error.__traceback__)[1:]:       # [0] is this runner
                print(f"        {Path(frame.filename).name}, line {frame.lineno}: {frame.line}")
            print(f"        {type(error).__name__}" + (f": {error}" if str(error) else ""))
    print(f"{len(tests) - failed}/{len(tests)} tests passed")
    sys.exit(1 if failed else 0)
