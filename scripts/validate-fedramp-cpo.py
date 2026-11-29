
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource


CPO_SCHEMA_ID = (
    "https://fedramp.gov/schemas/"
    "fedramp-certification-package-overview-schema-2026-06-24.json"
)

COMMON_SCHEMA_ID = (
    "https://fedramp.gov/schemas/"
    "fedramp-common-definitions-schema-2026-06-24.json"
)


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def main():
    if len(sys.argv) != 4:
        print(
            "Usage: python validate-fedramp-cpo.py "
            "<document.json> <cpo-schema.json> "
            "<common-schema.json>"
        )
        sys.exit(2)

    document_path = Path(sys.argv[1])
    cpo_schema_path = Path(sys.argv[2])
    common_schema_path = Path(sys.argv[3])

    document = load_json(document_path)
    cpo_schema = load_json(cpo_schema_path)
    common_schema = load_json(common_schema_path)

    if cpo_schema.get("$id") != CPO_SCHEMA_ID:
        raise ValueError("Unexpected CPO schema ID")

    if common_schema.get("$id") != COMMON_SCHEMA_ID:
        raise ValueError("Unexpected Common schema ID")

    common_resource = Resource.from_contents(common_schema)

    registry = Registry().with_resource(
        COMMON_SCHEMA_ID,
        common_resource
    )

    validator = Draft202012Validator(
        cpo_schema,
        registry=registry,
        format_checker=FormatChecker()
    )

    errors = sorted(
        validator.iter_errors(document),
        key=lambda error: list(error.absolute_path)
    )

    if errors:
        print("FedRAMP CPO validation FAILED")

        for error in errors:
            location = "/" + "/".join(
                str(part) for part in error.absolute_path
            )

            print(f"ERROR {location}: {error.message}")

        sys.exit(1)

    print("FedRAMP CPO validation PASSED")
    print(f"Document: {document_path}")
    print(f"Schema version: {cpo_schema.get('$schemaVersion')}")
    print("All structural and format checks passed.")


if __name__ == "__main__":
    main()
