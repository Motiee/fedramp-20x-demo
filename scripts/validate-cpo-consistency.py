
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

JSON_FILE = ROOT / "fedramp/certification-package-overview.json"
MARKDOWN_FILE = ROOT / "fedramp/certification-package-overview.md"
POLICY_INDEX_FILE = ROOT / "fedramp/policy-index.json"


errors = []


def check_equal(label, actual, expected):
    if actual != expected:
        errors.append(
            f"{label}: expected {expected!r}, got {actual!r}"
        )


def load_json(path):
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    return json.loads(path.read_text(encoding="utf-8"))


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

    table_lines = [
        line.strip()
        for line in lines
        if line.strip().startswith("|")
    ]

    if len(table_lines) < 2:
        raise ValueError("Markdown table not found")

    def parse_row(line):
        return [
            cell.strip()
            for cell in line.strip().strip("|").split("|")
        ]

    headers = parse_row(table_lines[0])

    rows = []

    for line in table_lines[1:]:
        cells = parse_row(line)

        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue

        if len(cells) != len(headers):
            raise ValueError(f"Invalid Markdown table row: {line}")

        rows.append(dict(zip(headers, cells)))

    return rows



def load_third_party_sections(content):
    section = get_section(
        content,
        "## 8. Third-Party Information Resources",
        2
    )

    matches = list(re.finditer(
        r"^### (8\.\d+)\s+(.+?)\s*$",
        section,
        re.MULTILINE
    ))

    result = {}

    for index, match in enumerate(matches):
        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(section)
        )

        block = section[start:end]

        # Skip explanatory subsections without a table.
        has_table = any(
            line.strip().startswith("|")
            for line in block.splitlines()
        )

        if not has_table:
            continue

        heading = match.group(2).strip()

        result[heading.lower()] = parse_first_table(block)

    return result



def next_index(heading, section):
    match = re.search(
        r"^### (8\.\d+)\s+" + re.escape(heading) + r"\s*$",
        section,
        re.MULTILINE
    )

    if not match:
        raise ValueError(f"Third-party section not found: {heading}")

    return match.group(1)


def main():
    cpo = load_json(JSON_FILE)
    policy_index = load_json(POLICY_INDEX_FILE)
    markdown = MARKDOWN_FILE.read_text(encoding="utf-8")

    print("Validating CPO JSON and Markdown consistency...")

    # 1. Document version and date
    json_version = cpo["packageMetadata"]["version"]

    version_match = re.search(
        r"^\*\*Document Version:\*\*\s*(.+)$",
        markdown,
        re.MULTILINE
    )

    if not version_match:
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

    if not date_match:
        errors.append("Last Updated not found in Markdown")
    else:
        check_equal(
            "Last updated date",
            date_match.group(1).strip(),
            cpo["packageMetadata"]["lastUpdated"][:10]
        )

    metadata = parse_first_table(
        get_section(markdown, "## 12. Package Metadata", 2)
    )

    metadata_version = next(
        (row["Value"] for row in metadata if row["Field"] == "Version"),
        None
    )

    check_equal(
        "Package metadata version",
        metadata_version,
        json_version
    )

    # 2. Service identification
    service_table = parse_first_table(
        get_section(markdown, "## 1. Service Identification", 2)
    )

    service_values = {
        row["Field"]: row["Value"]
        for row in service_table
    }

    identification = cpo["serviceIdentification"]

    service_fields = {
        "Provider Name": "providerName",
        "Service Name": "serviceName",
        "Service Acronym": "serviceAcronym",
        "Certification Type": "certificationType"
    }

    for markdown_key, json_key in service_fields.items():
        check_equal(
            markdown_key,
            service_values.get(markdown_key),
            identification.get(json_key)
        )

    # 3. Information resources
    resources_section = get_section(
        markdown,
        "### 6.3 Information Resources",
        3
    )

    resource_rows = parse_first_table(resources_section)

    json_resources = {
        item["resourceId"]: item
        for item in cpo.get("informationResources", [])
    }

    markdown_resources = {
        row["Resource ID"]: row
        for row in resource_rows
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

        check_equal(
            f"{resource_id} location",
            row["Location"],
            resource["location"]
        )

    # 4. Information flows
    flows_section = get_section(
        markdown,
        "## 7. Information Flows",
        2
    )

    flow_rows = parse_first_table(flows_section)

    markdown_flows = {
        row["Flow ID"]: row
        for row in flow_rows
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

    # 5. Third-party resources
    third_party_data = cpo["thirdPartyInformationResources"]
    third_party = third_party_data["nonCertified"]

    markdown_third_party = load_third_party_sections(markdown)

aliases = {
    "githubcom": "github",
    "trivy": "trivy",
    "flask": "flask"
}

    check_equal(
        "Third-party resource count",
        len(markdown_third_party),
        len(third_party)
    )

    for resource in third_party:
        first_word = re.sub(r"[^a-z0-9]","",resource["name"].split()[0].lower())
        alias = aliases.get(first_word, first_word)

        rows = markdown_third_party.get(alias)

        if rows is None:
            errors.append(
                f"Third-party resource missing from Markdown: {alias}"
            )
            continue

        values = {
            row["Field"]: row["Value"]
            for row in rows
        }

        check_equal(
            f"{alias} provider",
            values.get("Provider"),
            resource["provider"]
        )

        check_equal(
            f"{alias} website",
            values.get("Website"),
            resource["website"]
        )

    # 6. Vulnerability policy status
    policy_section = get_section(
        markdown,
        "## 9. Security Policies and Procedures",
        2
    )

    policy_rows = parse_first_table(policy_section)

    markdown_policy = next(
        (
            row for row in policy_rows
            if row["Document"] == "Vulnerability Management Policy"
        ),
        None
    )

    policies = policy_index.get("policies", [])

    if not policies:
        errors.append("No policies found in policy index")
    elif markdown_policy is None:
        errors.append("Vulnerability Management Policy missing from CPO")
    else:
        policy = policies[0]

        check_equal(
            "Vulnerability policy status",
            markdown_policy["Status"],
            policy["implementationStatus"]
        )

    # Final result
    if errors:
        print("\nCPO CONSISTENCY VALIDATION FAILED")

        for error in errors:
            print(f"ERROR: {error}")

        sys.exit(1)

    print("\nCPO CONSISTENCY VALIDATION PASSED")
    print(f"Package version: {json_version}")
    print(f"Information resources matched: {len(json_resources)}")
    print(f"Information flows matched: {len(json_flows)}")
    print(f"Third-party resources matched: {len(third_party)}")
    print("Vulnerability policy status: matched")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"VALIDATION ERROR: {exc}")
        sys.exit(1)
