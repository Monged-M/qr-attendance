"""Build a single source ZIP, excluding caches, environments and prior ZIPs."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", ".venv", "__pycache__", ".ruff_cache", ".pylint_cache"}


def main():
    """Package the complete folder with the expected week5/ and docs/week5/ paths."""
    archive = ROOT / "QR_Attendance_Week5.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as output:
        for path in sorted(ROOT.rglob("*")):
            relative = path.relative_to(ROOT)
            if not path.is_file() or path.suffix == ".zip" or EXCLUDED.intersection(relative.parts):
                continue
            output.write(path, relative.as_posix())
    with ZipFile(archive) as output:
        if output.testzip() is not None:
            raise RuntimeError("ZIP integrity check failed.")
        count = len(output.namelist())
    print(f"{archive}\n{count} files; {archive.stat().st_size:,} bytes; integrity passed.")


if __name__ == "__main__":
    main()
