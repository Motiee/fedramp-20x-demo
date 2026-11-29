
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

SOURCE = Path("trivy-results.json")
OUTPUT = Path("evidence/security-evidence.json")
REPORT = Path("evidence/assessment-report.md")


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(
            f"Trivy report not found: {SOURCE}"
        )

    raw = SOURCE.read_bytes()
    trivy = json.loads(raw)

    results = trivy.get("Results") or []

    findings = []
    packages = []

    for result in results:
        target = result.get("Target", "unknown")

        for package in result.get("Packages") or []:
            packages.append({
                "name": package.get("Name"),
                "version": package.get("Version"),
                "type": result.get("Type")
            })

        for category in (
            "Vulnerabilities",
            "Misconfigurations",
            "Secrets"
        ):
            for item in result.get(category) or []:
                findings.append({
                    "category": category,
                    "target": target,
                    "id": item.get("VulnerabilityID")
                    or item.get("ID"),
                    "severity": item.get("Severity", "UNKNOWN"),
                    "title": item.get("Title", "")
                })

    critical = sum(
        1 for f in findings
        if f["severity"].upper() == "CRITICAL"
    )

    high = sum(
        1 for f in findings
        if f["severity"].upper() == "HIGH"
    )

    status = (
        "NO_FINDINGS_REPORTED"
        if len(findings) == 0
        else "FINDINGS_REPORTED"
    )

    evidence = {
        "evidence_type": "security_scan",
        "status": status,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "scanner": {
            "name": "Trivy",
            "version": trivy.get("Trivy", {}).get("Version")
        },
        "source": trivy.get("Metadata", {}),
        "raw_report": {
            "file": str(SOURCE),
            "sha256": hashlib.sha256(raw).hexdigest()
        },
        "summary": {
            "packages_detected": len(packages),
            "total_findings": len(findings),
            "critical": critical,
            "high": high
        },
        "packages": packages,
        "findings": findings
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(evidence, indent=2),
        encoding="utf-8"
    )

    REPORT.write_text(
        "# Security Assessment Report\n\n"
        f"- Status: {status}\n"
        f"- Scanner: Trivy {evidence['scanner']['version']}\n"
        f"- Packages: {len(packages)}\n"
        f"- Total findings: {len(findings)}\n"
        f"- Critical: {critical}\n"
        f"- High: {high}\n"
        f"- Commit: {evidence['source'].get('Commit', 'unknown')}\n"
        f"- Raw report SHA256: "
        f"{evidence['raw_report']['sha256']}\n",
        encoding="utf-8"
    )

    print(f"Evidence generated: {OUTPUT}")
    print(f"Assessment report generated: {REPORT}")
    print(f"Status: {status}")


if __name__ == "__main__":
    main()
