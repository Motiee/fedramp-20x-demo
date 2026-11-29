
# DemoCloud - Certification Package Overview

**FedRAMP Program:** 20x  
**Training Scenario:** Class C  
**Document Version:** 0.2.0  
**Last Updated:** 2026-11-29  
**Document Status:** Educational Simulation

> IMPORTANT: DemoCloud is a fictional service used for an
> educational FedRAMP 20x laboratory. This document is not
> an actual FedRAMP certification package and does not
> represent an authorized or certified cloud service.

---

## 1. Service Identification

| Field | Value |
|---|---|
| Provider Name | DemoCloud (Fictional Training Provider) |
| Service Name | DemoCloud Security Validation Service |
| Service Acronym | DC-SVS |
| Certification Type | 20x |
| Certification Class | Class C (Training Scenario) |
| FedRAMP Package ID | DemoCloud (DC) - Placeholder |
| UEI Number | Not assigned |
| Website | https://github.com/Motiee/fedramp-20x-demo |
| Logo | [DemoCloud Logo](https://raw.githubusercontent.com/Motiee/fedramp-20x-demo/main/docs/assets/democloud-logo.svg) |

### Service Description

DemoCloud is a fictional cloud service offering used for
an educational FedRAMP 20x Class C laboratory.

The service demonstrates:

- Automated software security validation.
- Vulnerability detection.
- Security evidence generation.
- Machine-readable compliance reporting.
- Continuous security validation through GitHub Actions.

This is a training scenario and does not represent
an actual FedRAMP-certified cloud service.

---

## 2. Service Properties

| Property | Value |
|---|---|
| Service Model | SaaS |
| Deployment Model | Public Cloud (Training Assumption) |
| Business Category | Development Tools |
| Business Category | Cybersecurity & Risk Management |

---


## 3. Public Service List

| Service Name | Description | Security Category |
|---|---|---|
| DemoCloud Security Validation API | Source-code-only sample API for educational security validation. It is not deployed or available to customers. | Not formally determined |

The service is currently represented by application
source code in the public GitHub repository.

No production deployment exists, and no federal
customer data is processed.

FedRAMP certification class must not be confused
with a FIPS 199 security categorization.


---

## 4. Contact Information

### Security Contact

- Name: DemoCloud Security Team
- Email: security@democloud.example

### Sales Contact

- Name: DemoCloud Sales Team
- Email: sales@democloud.example

---

## 5. Documentation and Public Information

| Requirement | Current Status |
|---|---|
| Secure Configuration Guidance | Pending |
| Security Policies and Procedures | Partially documented - one draft policy; remaining policies pending |
| Trust Center | Not implemented |
| Documentation Repository | GitHub Repository |
| Next Ongoing Certification Report | Not applicable to this pre-certification simulation |
| FedRAMP Recognized Independent Assessor | Not selected |

The public GitHub repository is used for this educational
project. It is not being represented as a FedRAMP-compatible
Trust Center.

---


## 6. Minimum Assessment Scope

**Scope Status:** SIMULATED_NOT_FORMALLY_ASSESSED

**Certification Program:** FedRAMP 20x

**Target Certification Class:** C (Educational Simulation)

### 6.1 Data Types

The laboratory uses:

- Public source code.
- Synthetic training data.
- Synthetic security scan reports.

No actual federal customer data is processed.

### 6.2 Illustrative Security Categorization

The following values are training assumptions
based on FIPS 199 and have not been formally
approved or assessed.

| Security Objective | Illustrative Impact |
|---|---|
| Confidentiality | LOW |
| Integrity | LOW |
| Availability | LOW |
| Overall Impact | LOW |

These values are not an official federal
system security categorization.

### 6.3 Information Resources

| Resource ID | Information Resource | Type | Location | Scope Status |
|---|---|---|---|---|
| DCL-IR-001 | DemoCloud Flask API | Application Source Code | app/main.py | Included in Training Scope |
| DCL-IR-002 | DemoCloud GitHub Repository | Source Code Repository | GitHub | Included in Training Scope |
| DCL-IR-003 | GitHub Actions Execution Environment | CI/CD Execution Platform | security-validation.yml | Included in Training Scope |
| DCL-IR-004 | Security Evidence Artifact Storage | Evidence Storage | GitHub Actions Artifacts | Included in Training Scope |
| DCL-IR-005 | Trivy Security Scanner | Security Scanning Software | GitHub Actions | Included in Training Scope |
| DCL-IR-006 | Flask Dependency | Third-Party Software Component | requirements.txt | Included in Training Scope |

### 6.4 Scope Limitations

- No production deployment exists.
- No real federal customer data is processed.
- The assessment boundary is illustrative.
- Independent review is pending.
- The FIPS 199 categorization is an educational assumption.

---


## 7. Information Flows

The laboratory currently documents five information
flows.

| Flow ID | Source | Destination | Information | Purpose |
|---|---|---|---|---|
| DCL-FLOW-001 | Developer Workstation | GitHub Repository | Source code, configuration, documentation | Source code management |
| DCL-FLOW-002 | GitHub Repository | GitHub Actions Runner | Application source, workflow definitions, dependencies | CI/CD execution |
| DCL-FLOW-003 | Trivy Vulnerability Database Distribution | GitHub Actions Runner | Vulnerability database and security advisory metadata | Vulnerability analysis |
| DCL-FLOW-004 | GitHub Actions Runner | GitHub Actions Artifact Storage | Trivy reports and security evidence | Evidence retention |
| DCL-FLOW-005 | GitHub Actions Artifact Storage | Simulated Assessor | Scan reports and FedRAMP validation evidence | Assessment review |

### 7.1 Transport Protection

The laboratory uses HTTPS for repository,
workflow, vulnerability database, and artifact
transfers.

### 7.2 Data Classification

No federal customer data is transferred through
these information flows.

All information is limited to public source code,
synthetic training information, and security reports.

A formal information-flow and security-category
assessment remains pending.


---


## 8. Third-Party Information Resources

The laboratory documents three non-FedRAMP-certified
third-party resources for educational scope analysis.

### 8.1 GitHub

| Field | Value |
|---|---|
| Provider | GitHub, Inc. |
| Website | https://github.com |
| Services | Repository Hosting, GitHub Actions, Artifact Storage |
| Usage | Source code hosting, CI/CD, evidence storage |

**Configuration:**

- Public GitHub repository.
- GitHub-hosted Ubuntu runners.
- Push, Pull Request, and manual workflow execution.
- Read-only repository content permission.
- Artifact retention: 30 days.

**Mitigation Measures:**

- Only public source code and synthetic training data are used.
- No real federal customer data or production credentials are stored.
- Workflow permissions are restricted to contents: read.

**Compensating Controls:**

- Original scan reports are retained.
- Evidence includes Commit ID and SHA256.
- Assessment outputs are reviewed separately.

No claim is made that the GitHub.com services
used in this simulation are FedRAMP authorized.

### 8.2 Trivy

| Field | Value |
|---|---|
| Provider | Aqua Security Open Source Project |
| Website | https://trivy.dev/ |
| Usage | Filesystem vulnerability and misconfiguration scanning |
| Action Version | v0.36.0 |

**Mitigation Measures:**

- Scanner runs within CI/CD.
- Scanner version is explicitly declared.
- Scan results are retained for review.

**Compensating Controls:**

- Original JSON report is preserved.
- Evidence contains the original report SHA256.
- Assessor can independently inspect scan results.

### 8.3 Flask

| Field | Value |
|---|---|
| Provider | Pallets Projects |
| Website | https://flask.palletsprojects.com/ |
| Version | 3.1.2 |
| Usage | Python web framework dependency |

**Configuration:**

Flask 3.1.2 is declared in requirements.txt.
The application is not currently deployed.

**Mitigation Measures:**

- Dependency version is explicitly pinned.
- Dependency information is scanned automatically.

**Compensating Controls:**

- Application is not deployed to production.
- No federal customer data is processed.
- Dependency changes are subject to security scanning.

### 8.4 Assessment Limitation

The inclusion of these resources in this educational
scope does not establish FedRAMP authorization,
certification, or compliance.

A formal assessment of third-party services,
their configurations, and their impact on the
system boundary has not been performed.

---

## 9. Security Policies and Procedures

The following documentation is planned:

| Document | Status |
|---|---|
| Vulnerability Management Policy | Draft - Educational Simulation |
| Access Control Policy | Pending |
| Secure Development Procedure | Pending |
| Security Incident Response Procedure | Pending |

---

## 10. Cryptographic Module Documentation

No production cryptographic module has been identified
for this educational simulation.

Cryptographic module identification and applicable
validation documentation remain pending.

---

## 11. Independent Assessment Summary

**Assessment Status:** NOT PERFORMED

No FedRAMP Recognized Independent Assessment Service
has assessed DemoCloud.

For a real Class C certification, the overall summary
of the independent assessment must be supplied by
the independent assessor under IVV-IAS-OSA.

This section is intentionally incomplete in the
educational simulation. No assessor identity,
assessment result, or certification status is fabricated.

---

## 12. Package Metadata

| Field | Value |
|---|---|
| Responsible Official | DemoCloud Security Program Owner |
| Title | FedRAMP Certification Package Owner |
| Contact | package-owner@democloud.example |
| Version | 0.2.0 |
| Last Updated | 2026-11-29T00:00:00Z |
| Source of Update | Added simulated Minimum Assessment Scope, information resources, information flows, and third-party resource details. |

---

## 13. Compliance Notes

This document is an educational implementation.

The following requirements require further work:

- CPO-CSO-MTD
- CDS-CSO-PUB
- CDS-CSO-SVC
- CDS-CSO-IRP
- MAS-CSO-IIR
- MAS-CSO-FLO
- MAS-CSO-TPR
- CMU-CSO-CMD
- IVV-CSO-ICP
- CPO-CSO-OSA

The current document must not be interpreted as
evidence of FedRAMP certification or compliance.
