"""Package tracked lab sources or lightweight deliverables without weights, caches or credentials."""
import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", action="store_true")
    args = ap.parse_args()
    folders = ["results", "submission"]
    if args.source:
        folders += ["labkit", "logix", "steps", "tests", "tools", "notebooks", "data", "assets", "guide", "examples"]
    files = [p for p in ROOT.glob("*") if p.suffix in {".md", ".py"}]
    if args.source:
        files += [ROOT / "requirements.txt", ROOT / ".gitignore"]
    for folder in folders:
        files += [p for p in (ROOT / folder).rglob("*") if p.is_file()
                  and not any(x.startswith(".") or x == "__pycache__" for x in p.relative_to(ROOT / folder).parts)
                  and p.suffix not in {".pyc", ".gguf", ".safetensors", ".bin"}]
    out = ROOT / ("lab21-source.zip" if args.source else "lab21-submission.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(set(files)):
            z.write(p, p.relative_to(ROOT).as_posix())
    print(out)


if __name__ == "__main__":
    main()
