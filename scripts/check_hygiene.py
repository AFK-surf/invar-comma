"""Check publishable files and commit messages for private infrastructure."""
import argparse
from pathlib import Path
import re
import subprocess

private = re.compile(
    r"/(?:Users|home)/[A-Za-z0-9_.-]+/|file[:]//|\.agents?/skills/|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}|"
    r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}|"
    r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b",
    re.I,
)
trailer = re.compile(r"^(?:co-authored-by|generated-by|assisted-by|signed-off-by:.*\[bot\])\s*:?", re.I | re.M)


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commits", metavar="BASE")
    args = parser.parse_args()
    failed = False
    for name in git("ls-files", "-co", "--exclude-standard", "-z").split(b"\0"):
        if not name:
            continue
        path = Path(name.decode())
        if private.search(str(path)):
            print(f"{path}: private path")
            failed = True
        if path.is_file():
            for i, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
                if private.search(line):
                    print(f"{path}:{i}: private reference")
                    failed = True
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"], stdout=subprocess.DEVNULL).returncode == 0:
        revision = f"{args.commits}..HEAD" if args.commits else "HEAD"
        legacy_trailer_exempt = {"b51647dfc26ea9257790cca5d88c807113331aa4"}
        for sha in git("rev-list", revision).decode().splitlines():
            message = git("show", "-s", "--format=%B", sha).decode()
            if private.search(message) or (sha not in legacy_trailer_exempt and trailer.search(message)):
                print(f"{sha}: private reference or disallowed trailer")
                failed = True
    if not failed:
        print("Repository hygiene passed.")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
