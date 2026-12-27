import sys
from pathlib import Path


def main():
    failures = []
    requirements_path = Path("requirements.txt")
    docs_path = Path("docs")

    if not requirements_path.exists():
        failures.append("Missing requirements.txt")

    if not docs_path.exists():
        failures.append("Missing docs folder")

    if requirements_path.exists():
        with open(requirements_path, encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                if "==" not in stripped:
                    failures.append(f"Requirement {stripped} is not pinned with ==")

    for failure in failures:
        print(failure)

    if failures:
        sys.exit(1)
    else:
        print("Release check passed")
        sys.exit(0)


if __name__ == "__main__":
    main()
