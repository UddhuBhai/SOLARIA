import argparse

from solaria.renderer.flower import create_sunflower


def parse_languages(value):
    """Parse comma-separated language names or NAME:WEIGHT pairs."""
    if not value:
        return {}
    result = {}
    for entry in value.split(","):
        entry = entry.strip()
        if not entry:
            continue
        if ":" in entry:
            name, raw_weight = entry.rsplit(":", 1)
            try:
                weight = float(raw_weight)
            except ValueError as exc:
                raise argparse.ArgumentTypeError(f"Invalid weight in '{entry}'") from exc
        else:
            name, weight = entry, 1.0
        if weight <= 0:
            raise argparse.ArgumentTypeError("Language weights must be positive")
        result[name.strip()] = result.get(name.strip(), 0) + weight
    return result


def main():
    parser = argparse.ArgumentParser(description="SOLARIA — a living flower, grown from code")
    parser.add_argument("--mode", choices=("classic", "signature", "spectrum"), default="classic")
    parser.add_argument("--languages", type=parse_languages, default={},
                        help="Comma-separated languages, optionally weighted (e.g. Python:45,JavaScript:30,CSS:25)")
    parser.add_argument("--output", help="Optional output image path")
    args = parser.parse_args()

    if args.mode == "spectrum" and not args.languages:
        parser.error("Spectrum Bloom requires --languages")

    print("SOLARIA is awakening...")
    create_sunflower(mode=args.mode, languages=args.languages, output=args.output)
    print("Your bloom is ready!")


if __name__ == "__main__":
    main()
