import argparse
import os

from solaria.renderer.flower import create_sunflower
from solaria.github_collector import collect_language_report, language_percentages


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
        if not name.strip() or weight <= 0:
            raise argparse.ArgumentTypeError("Language names and weights must be valid and weights positive")
        result[name.strip()] = result.get(name.strip(), 0) + weight
    return result


def main():
    parser = argparse.ArgumentParser(description="SOLARIA — a living flower, grown from code")
    parser.add_argument("--mode", choices=("classic", "signature", "spectrum"), default="classic")
    parser.add_argument("--languages", type=parse_languages, default={},
                        help="Comma-separated languages, optionally weighted")
    parser.add_argument("--github-user", help="Collect languages from repositories owned by this GitHub user")
    parser.add_argument("--include-forks", action="store_true", help="Include forked repositories in language totals")
    parser.add_argument("--output", help="Optional output image path")
    args = parser.parse_args()

    languages = args.languages
    if args.github_user:
        try:
            report = collect_language_report(args.github_user, include_forks=args.include_forks)
        except Exception as exc:
            parser.error(str(exc))
        byte_counts = report["language_bytes"]
        languages = language_percentages(byte_counts)
        if not languages:
            parser.error(f"No language data found for GitHub user '{args.github_user}'.")
        print()
        print("SOLARIA — GITHUB LANGUAGE REPORT")
        print(f"GitHub user: {args.github_user}")
        print(f"Repositories scanned: {report['repositories_scanned']}")
        print(f"Total language bytes: {report['total_bytes']:,}")
        print()
        print("Language distribution:")
        for name, percentage in languages.items():
            print(f"  {name:<18} {percentage:>5.1f}%  ({byte_counts[name]:,} bytes)")
        print()

    if args.mode == "spectrum" and not languages:
        parser.error("Spectrum Bloom requires --languages or --github-user")

    print("SOLARIA is awakening...")
    create_sunflower(mode=args.mode, languages=languages, output=args.output)
    print("Your bloom is ready!")


if __name__ == "__main__":
    main()
