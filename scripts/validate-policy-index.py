
import json
import re
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
INDEX_FILE = ROOT / "fedramp/policy-index.json"

WORD_PATTERN = re.compile(
    r"[^\W_]+(?:[-'][^\W_]+)*",
    flags=re.UNICODE
)

EXPECTED_WORD_COUNT_METHOD = (
    "Unicode alphanumeric tokens; "
    "hyphenated terms count as one token; "
    "Markdown formatting markers are excluded."
)


def count_words(content):
    """Count Unicode alphanumeric tokens."""
    return len(WORD_PATTERN.findall(content))


def get_metadata_value(content, key):
    """Read a value from the Markdown metadata table."""
    pattern = (
        r"^\|\s*"
        + re.escape(key)
        + r"\s*\|\s*(.*?)\s*\|\s*$"
    )

    match = re.search(pattern, content, re.MULTILINE)

    return match.group(1).strip() if match else None


def validate_policy(policy):
    errors = []

    required_fields = [
        "policyName",
        "documentId",
        "fileName",
        "documentLocation",
        "summary",
        "wordCount",
        "wordCountMethod",
        "currentVersion",
        "lastUpdated",
        "relatedFedRAMPPractices"
    ]

    for field in required_fields:
        if field not in policy:
            errors.append(f"Missing field: {field}")

    if errors:
        return errors

    # Validate the document location.
    relative_path = Path(policy["documentLocation"])

    if relative_path.is_absolute() or ".." in relative_path.parts:
        return ["Invalid document location"]

    document_path = (ROOT / relative_path).resolve()

    if ROOT.resolve() not in document_path.parents:
        return ["Document path escapes repository root"]

    if not document_path.is_file():
        return [
            f"Policy document not found: "
            f"{policy['documentLocation']}"
        ]

    if document_path.name != policy["fileName"]:
        errors.append("fileName does not match documentLocation")

    content = document_path.read_text(encoding="utf-8")

    # Validate policy title.
    title_match = re.search(
        r"^#\s+(.+?)\s*$",
        content,
        re.MULTILINE
    )

    if not title_match:
        errors.append("Markdown document title not found")
    elif title_match.group(1) != policy["policyName"]:
        errors.append("Policy title mismatch")

    # Validate actual word count.
    actual_count = count_words(content)

    if policy["wordCountMethod"] != EXPECTED_WORD_COUNT_METHOD:
        errors.append("Unsupported wordCountMethod")

    if policy["wordCount"] != actual_count:
        errors.append(
            f"Word count mismatch: "
            f"index={policy['wordCount']}, "
            f"actual={actual_count}"
        )

    # Validate document metadata.
    metadata_checks = {
        "Document ID": "documentId",
        "Version": "currentVersion",
        "Last Updated": "lastUpdated"
    }

    for markdown_key, json_key in metadata_checks.items():
        actual_value = get_metadata_value(content, markdown_key)

        if actual_value is None:
            errors.append(f"Missing Markdown metadata: {markdown_key}")
        elif actual_value != str(policy[json_key]):
            errors.append(
                f"{markdown_key} mismatch: "
                f"index={policy[json_key]}, "
                f"document={actual_value}"
            )

    # Validate ISO date.
    try:
        date.fromisoformat(policy["lastUpdated"])
    except ValueError:
        errors.append("lastUpdated is not a valid ISO date")

    if not isinstance(policy["relatedFedRAMPPractices"], list):
        errors.append("relatedFedRAMPPractices must be an array")

    return errors


def main():
    if not INDEX_FILE.is_file():
        print(f"Index not found: {INDEX_FILE}")
        sys.exit(1)

    with INDEX_FILE.open(encoding="utf-8") as file:
        index = json.load(file)

    policies = index.get("policies")

    if not isinstance(policies, list) or not policies:
        print("No policies found in policy index")
        sys.exit(1)

    all_errors = []

    for policy in policies:
        print(f"\nValidating: {policy.get('policyName', 'Unknown')}")

        errors = validate_policy(policy)

        if errors:
            for error in errors:
                print(f"ERROR: {error}")
                all_errors.append(error)
        else:
            print("PASS: Policy metadata is consistent")
            
            document = (
                ROOT / policy["documentLocation"]
            ).read_text(encoding="utf-8")

            print(f"Word count: {count_words(document)}")
            print(f"Version: {policy['currentVersion']}")
            print(f"Last updated: {policy['lastUpdated']}")

    if all_errors:
        print("\nPOLICY INDEX VALIDATION FAILED")
        sys.exit(1)

    print("\nPOLICY INDEX VALIDATION PASSED")


if __name__ == "__main__":
    main()
