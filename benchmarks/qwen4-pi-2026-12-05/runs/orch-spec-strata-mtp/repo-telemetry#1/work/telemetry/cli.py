import sys
from .parse import parse_lines
from .stats import summary


def main(path):
    with open(path, encoding="utf-8") as f:
        records, skipped = parse_lines(f)
    for sensor, s in sorted(summary(records).items()):
        print(f"{sensor}: n={s['n']} min={s['min']:g} max={s['max']:g} mean={s['mean']:.3f} p95={s['p95']:g}")
    print(f"skipped {skipped}")


if __name__ == "__main__":
    main(sys.argv[1])
