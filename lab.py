"""Compare contract checks with a separately supplied age rule."""
import argparse
import json
from datetime import date
from pathlib import Path

SPEC = json.loads(Path(__file__).with_name("openapi.json").read_text())
SCHEMA = SPEC["components"]["schemas"]["QuoteRequest"]


def check_fields(payload):
    """Check only the two required calendar dates in this example."""
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    dates = {}
    for field in SCHEMA["required"]:
        raw = payload.get(field)
        try:
            parsed = date.fromisoformat(raw)
            if parsed.isoformat() != raw:
                raise ValueError
        except (TypeError, ValueError):
            raise ValueError(f"{field} must be a date in YYYY-MM-DD format") from None
        dates[field] = parsed
    return dates


def evaluate(payload, minimum=None):
    dates = check_fields(payload)
    age = (dates["policyStartDate"] - dates["dateOfBirth"]).days
    if minimum is None:
        return age, "Unknown (ask for the age rule)"
    if minimum < 0:
        raise ValueError("Minimum age must be nonnegative")
    return age, "Eligible" if age >= minimum else "Ineligible"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--birth", default="2026-01-01")
    parser.add_argument("--start", nargs="+", default=["2026-03-01", "2026-03-02"])
    parser.add_argument("--minimum", type=int, help="Minimum age in elapsed days")
    args = parser.parse_args()
    for start in args.start:
        try:
            age, result = evaluate({"dateOfBirth": args.birth, "policyStartDate": start},
                                   args.minimum)
        except ValueError as error:
            parser.error(str(error))
        print(f"{start} | Fields OK | {age} days | {result}")
