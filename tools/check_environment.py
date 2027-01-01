"""Fast checks for the code-first animation environment."""
import importlib.util
import platform
import sys


def main() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")
    if sys.version_info < (3, 10):
        print("ERROR: Python 3.10 or newer is required.")
        return 1
    missing = [name for name in ("pytest",) if importlib.util.find_spec(name) is None]
    if missing:
        print("ERROR: Missing Python modules: " + ", ".join(missing))
        return 1
    print("ENVIRONMENT_CHECK_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
