"""Run LogiX checkpoints on Colab GPU, stopping at the first failed command."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--start", type=int, default=1, choices=range(1, 5))
    a = ap.parse_args()
    if a.limit <= 0 or a.batch <= 0:
        ap.error("limit and batch must be positive")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        if a.start <= 1:
            # Decision last: everything overwrites results/mask_audit.json.
            run("steps/1_mask_audit.py", "--mode", "everything")
            run("steps/1_mask_audit.py")
        if a.start <= 2:
            import torch
            if not torch.cuda.is_available():
                raise RuntimeError("Select a Colab T4 GPU runtime before training.")
            run("steps/2_train.py", "--smoke")
            run("steps/2_train.py")
        if a.start <= 3:
            run("steps/3_compare.py", "--adapter", "adapters/n21-lora", "--limit", str(a.limit),
                "--batch", str(a.batch), "--k", "3", "--label", "live")
        import torch
        if torch.cuda.is_available():
            os.environ.setdefault("N21_GPU_LAYERS", "99")
        run("steps/4_export.py", "--adapter", "adapters/n21-lora", "--limit", str(a.limit), "--k", "3")
    finally:
        run("tools/prepare_submission.py")
    run("verify.py")


if __name__ == "__main__":
    main()
