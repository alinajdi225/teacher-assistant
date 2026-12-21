"""Run the Teacher Assistant Crew.

Usage:
  python main.py notes/math_fractions.txt          # read notes from a file
  python main.py --text "Intro to the C major scale..."   # pass notes directly
  python main.py                                   # you'll be asked to paste notes

Options:
  --duration "45 minutes"   lesson length (default: 45 minutes)
  --out outputs             folder for the generated Markdown files
"""

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # picks up ANTHROPIC_API_KEY from a .env file if present

from teacher_crew import build_crew  # noqa: E402


def read_notes(args: argparse.Namespace) -> str:
    if args.text:
        return args.text
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            sys.exit(f"Notes file not found: {path}")
        return path.read_text(encoding="utf-8")
    print("Paste your lesson notes, then press Ctrl+Z and Enter (Windows) "
          "or Ctrl+D (Mac/Linux):")
    return sys.stdin.read()


def main() -> None:
    parser = argparse.ArgumentParser(description="Teacher Assistant Crew")
    parser.add_argument("file", nargs="?", help="path to a .txt file with notes")
    parser.add_argument("--text", help="notes passed directly as text")
    parser.add_argument("--duration", default="45 minutes", help="lesson length")
    parser.add_argument("--out", default="outputs", help="output folder")
    args = parser.parse_args()

    notes = read_notes(args).strip()
    if not notes:
        sys.exit("No notes given.")

    Path(args.out).mkdir(parents=True, exist_ok=True)
    crew = build_crew(output_dir=args.out)
    result = crew.kickoff(inputs={"notes": notes, "duration": args.duration})

    print("\n" + "=" * 60)
    print("Done! Files written to:", Path(args.out).resolve())
    for task_output in result.tasks_output:
        print(f"  - {task_output.agent}: {task_output.summary}")


if __name__ == "__main__":
    main()
