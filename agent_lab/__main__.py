"""Run with `python -m agent_lab [--output PATH]`."""
import argparse
import json
from pathlib import Path

from .experiment import run_suite


def main() -> None:
    parser = argparse.ArgumentParser(description='Run the offline tool retry experiment.')
    parser.add_argument('--output', type=Path, help='write a reproducible JSON evidence report')
    args = parser.parse_args()
    report = run_suite()
    if args.output is not None:
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_bytes((json.dumps(report, indent=2) + '\n').encode('utf-8'))
        except OSError as error:
            parser.error(f'cannot write report: {error}')
    print('Synthetic fixtures only: these are not real-world agent success rates.')
    print(f'{"Policy":<20} {"Correct":>9} {"Safe":>9} {"Attempts":>9} {"Duplicates":>11}')
    for row in report['summary']:
        print(f'{row["policy"]:<20} '
              f'{row["successes"]:>6}/{row["cases"]:<2} '
              f'{row["safe_successes"]:>6}/{row["cases"]:<2} '
              f'{row["attempts"]:>9} {row["duplicate_side_effects"]:>11}')
    if args.output is not None:
        print(f'Report: {args.output}')


if __name__ == '__main__':
    main()
