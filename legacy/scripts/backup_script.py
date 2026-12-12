"""Standalone backup helper. Never deletes older backups."""
import argparse
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from src.scanner import AcSecurity

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="Directory to back up")
    try:
        print(AcSecurity(parser.parse_args().project).backup_code())
    except (OSError, ValueError) as error:
        parser.error(str(error))
