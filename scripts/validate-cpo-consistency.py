
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent.parent

JSON_FILE = ROOT / "fedramp/certification-package-overview.json"
MARKDOWN_FILE = ROOT / "fedramp/certification-package-overview.md"
POLICY_INDEX_FILE = ROOT / "fedramp/policy-index.json"

errors = []


def load_json(path):
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    with path.open(encoding="utf-8") as file:
        return json.load(file)


def check_equal(label, actual, expected):
    if actual != expected:
        errors.append(
            f"{label}: expected {expected!r}, got {actual!r}"
        )


def get_section(content, heading, level):
    lines = content.splitlines()
    start = None

    for index, line in enumerate(lines):
        if line.strip() == heading:
            start = index
            break

    if start is None:
        raise ValueError(f"Markdown section not found: {heading}")

    result = []

    for line in lines[start + 1:]:
        match = re.match(r"^(#{1,6})\s+", line)

        if match and len(match.group(1)) <= level:
            break

        result.append(line)

    return "\n".join(result)


def parse_first_table(content):
    lines = content.splitlines()
    table_lines = []
    started = False

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("|"):
            table_lines.append(stripped)
            started = True
        elif started:
            break

    if len(table_lines) < 2:
        return None

    def parse_row(line):
        return [
            cell.strip()
            for cell in line.strip().strip("|").split("|")
        ]

    headers = parse_row(table_lines[0])
    rows = []

    for line in table_lines[1:]:
        cells = parse_row(line)

        is_separator = all(
            re.fullmatch(r":?-{3,}:?", cell)
            for cell in cells
        )

        if is_separator:
            continue

        if len(cells) != len(headers):
            raise ValueError(
                f"Invalid Markdown table row: {line}"
            )

        rows.append(dict(zip(headers, cells)))

    return rows


def normalize_name(value):
    return re.sub(
        r"[^a-z0-9]",
        "",
        value.casefold()
    )


def third_party_key(value):
    normalized = normalize_name(value)

    if normalized.startswith("github"):
        return "github"

    return normalized


def load_third_party_sections(content):
    section = get_section(
        content,
        "## 8. Third-Party Information Resources",
        2
    )

    pattern = re.compile(
        r"^###\s+(8\.\d+)\s+(.+?)\s*$",
        re.MULTILINE
    )

    headings = list(pattern.finditer(section))
    result = {}

    for index, match in enumerate(headings):
        start = match.end()

        if index + 1 < len(headings):
            end = headings[index + 1].start()
        else:
            end = len(section)

        block = section[start:end]
        rows = parse_first_table(block)

        # Explanatory headings without a table are not resources.
        if rows is None:
            continue

        heading_name = match.group(2).strip()
        key = third_party_key(heading_name)

        if key in result:
            raise ValueError(
                f"Duplicate third-party section: {heading_name}"
            )

        result[key] = rows

    return result


def location_matches(markdown_location, json_location):
    actual = markdown_location.strip()
    expected = json_location.strip()

    if actual == expected:
        return True

    # Human-readable GitHub label versus canonical repository URL.
    if actual == "GitHub":
        parsed = urlparse(expected)

        if parsed.hostname in ("github.com", "www.github.com"):
            return True

    # A Markdown filename may represent a full repository path.
    if Path(expected).name == actual:
        return True

    # Human-readable workflow label versus its descriptive JSON value.
    if (
        actual == "GitHub Actions"
        and expected == "GitHub Actions workflow"
    ):
        return True

    return False


def validate_document_metadata(cpo, markdown):
    package_metadata = cpo["packageMetadata"]
    json_version = package_metadata["version"]

    version_match = re.search(
        r"^\*\*Document Version:\*\*\s*(.+)$",
        markdown,
        re.MULTILINE
    )

    if version_match is None:
        errors.append("Document Version not found in Markdown")
    else:
        check_equal(
            "Document version",
            version_match.group(1).strip(),
            json_version
        )

    date_match = re.search(
        r"^\*\*Last Updated:\*\*\s*(.+)$",
        markdown,
        re.MULTILINE
    )

    if date_match is None:
        errors.append("Last Updated not found in Markdown")
    else:
        check_equal(
            "Last Updated",
            date_match.group(1).strip(),
            package_metadata["lastUpdated"][:10]
        )

    rows = parse_first_table(
        get_section(
            markdown,
            "## 12. Package Metadata",
            2
        )
    )

    if rows is None:
        errors.append("Package Metadata table not found")
        return

    metadata = {
        row["Field"]: row["Value"]
        for row in rows
    }

    check_equal(
        "Package metadata version",
        metadata.get("Version"),
        json_version
    )


def validate_service_identification(cpo, markdown):
    rows = parse_first_table(
        get_section(
            markdown,
            "## 1. Service Identification",
            2
        )
    )

    if rows is None:
        errors.append("Service Identification table not found")
        return

    values = {
        row["Field"]: row["Value"]
        for row in rows
    }

    identification = cpo["serviceIdentification"]

    field_mapping = {
        "Provider Name": "providerName",
        "Service Name": "serviceName",
        "Service Acronym": "serviceAcronym",
        "Certification Type": "certificationType"
    }

    for markdown_field, json_field in field_mapping.items():
        check_equal(
            markdown_field,
            values.get(markdown_field),
            identification.get(json_field)
        )


def validate_information_resources(cpo, markdown):
    section = get_section(
        markdown,
        "### 6.3 Information Resources",
        3
    )

    rows = parse_first_table(section)

    if rows is None:
        errors.append("Information Resources table not found")
        return 0

    markdown_resources = {
        row["Resource ID"]: row
        for row in rows
    }

    json_resources = {
        item["resourceId"]: item
        for item in cpo.get("informationResources", [])
    }

    check_equal(
        "Information resource count",
        len(markdown_resources),
        len(json_resources)
    )

    for resource_id, resource in json_resources.items():
        row = markdown_resources.get(resource_id)

        if row is None:
            errors.append(
                f"Resource missing from Markdown: {resource_id}"
            )
            continue

        check_equal(
            f"{resource_id} name",
            row["Information Resource"],
            resource["resourceName"]
        )

        check_equal(
            f"{resource_id} type",
            row["Type"],
            resource["resourceType"]
        )

        if not location_matches(
            row["Location"],
            resource["location"]
        ):
            errors.append(
                f"{resource_id} location mismatch: "
                f"Markdown={row['Location']!r}, "
                f"JSON={resource['location']!r}"
            )

    return len(json_resources)


def validate_information_flows(cpo, markdown):
    section = get_section(
        markdown,
        "## 7. Information Flows",
        2
    )

    rows = parse_first_table(section)

    if rows is None:
        errors.append("Information Flows table not found")
        return 0

    markdown_flows = {
        row["Flow ID"]: row
        for row in rows
    }

    json_flows = {
        item["flowId"]: item
        for item in cpo.get("informationFlows", [])
    }

    check_equal(
        "Information flow count",
        len(markdown_flows),
        len(json_flows)
    )

    for flow_id, flow in json_flows.items():
        row = markdown_flows.get(flow_id)

        if row is None:
            errors.append(
                f"Flow missing from Markdown: {flow_id}"
            )
            continue

        check_equal(
            f"{flow_id} source",
            row["Source"],
            flow["source"]
        )

        check_equal(
            f"{flow_id} destination",
            row["Destination"],
            flow["destination"]
        )

    return len(json_flows)


def validate_third_party_resources(cpo, markdown):
    third_party = (
        cpo.get("thirdPartyInformationResources", {})
        .get("nonCertified", [])
    )

    markdown_resources = load_third_party_sections(markdown)

    check_equal(
        "Third-party resource count",
        len(markdown_resources),
        len(third_party)
    )

    for resource in third_party:
        key = third_party_key(resource["name"])
        rows = markdown_resources.get(key)

        if rows is None:
            errors.append(
                f"Third-party resource missing from Markdown: {key}"
            )
            continue

        values = {
            row["Field"]: row["Value"]
            for row in rows
        }

        check_equal(
            f"{key} provider",
            values.get("Provider"),
            resource["provider"]
        )

        check_equal(
            f"{key} website",
            values.get("Website"),
            resource["website"]
        )

    return len(third_party)


def validate_policy_status(markdown, policy_index):
    section = get_section(
        markdown,
        "## 9. Security Policies and Procedures",
        2
    )

    rows = parse_first_table(section)

    if rows is None:
        errors.append("Security Policies table not found")
        return

    markdown_policy = next(
        (
            row for row in rows
            if row.get("Document") == "Vulnerability Management Policy"
        ),
        None
    )

    policies = policy_index.get("policies", [])

    policy = next(
        (
            item for item in policies
            if item.get("documentId") == "DCL-POL-VULN-001"
        ),
        None
    )

    if markdown_policy is None:
        errors.append(
            "Vulnerability Management Policy missing from CPO"
        )
        return

    if policy is None:
        errors.append(
            "Vulnerability Management Policy missing from policy index"
        )
        return

    check_equal(
        "Vulnerability policy status",
        markdown_policy.get("Status"),
        policy.get("implementationStatus")
    )


def main():
    cpo = load_json(JSON_FILE)
    policy_index = load_json(POLICY_INDEX_FILE)
    markdown = MARKDOWN_FILE.read_text(encoding="utf-8")

    print("Validating CPO JSON and Markdown consistency...")

    validate_document_metadata(cpo, markdown)
    validate_service_identification(cpo, markdown)

    resource_count = validate_information_resources(
        cpo,
        markdown
    )

    flow_count = validate_information_flows(
        cpo,
        markdown
    )

    third_party_count = validate_third_party_resources(
        cpo,
        markdown
    )

    validate_policy_status(
        markdown,
        policy_index
    )

    if errors:
        print("\nCPO CONSISTENCY VALIDATION FAILED")

        for error in errors:
            print(f"ERROR: {error}")

        sys.exit(1)

    print("\nCPO CONSISTENCY VALIDATION PASSED")
    print(f"Package version: {cpo['packageMetadata']['version']}")
    print(f"Information resources matched: {resource_count}")
    print(f"Information flows matched: {flow_count}")
    print(f"Third-party resources matched: {third_party_count}")
    print("Vulnerability policy status: matched")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        FileNotFoundError,
        json.JSONDecodeError
    ) as exc:
        print(f"VALIDATION ERROR: {exc}")
        sys.exit(1)
