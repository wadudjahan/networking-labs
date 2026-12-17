# Networking labs - Md. Wadud Jahan

I am developing my network administration skills through practical labs and clear documentation. My current foundation includes VLAN configuration and Cisco switch configuration.

I have enrolled in a four-month **CCNA Network Administration course from January to April 2027** and am preparing toward the certification exam.

[LinkedIn](https://www.linkedin.com/in/wadudjahan/) | [GitHub profile](https://github.com/wadudjahan)

## Project index

| Project | Status | Material available |
| --- | --- | --- |
| [01 - VLAN and trunk troubleshooting](projects/01-vlan-troubleshooting/README.md) | Planned exercise; device tests not yet run | Topology, reference configurations, controlled fault, blank test matrix |
| [Portfolio preparation utility](automation/README.md) | Implemented offline starter; nine local tests pass | Python source, tests, Windows instructions, evidence checks, local queue planning |

The first networking lab is a design to build and verify. Expected results are labelled as expectations; actual device results will be added after testing. The preparation utility does not execute networking labs, post to LinkedIn, or publish to GitHub.

## Planned learning sequence

1. VLANs, addressing and trunk troubleshooting.
2. Resilient switching with LACP and Rapid PVST+.
3. IPv4/IPv6 routing and OSPF on suitable devices.
4. Branch services: DHCP, DNS and NAT/PAT.
5. Access policies and secure administration.
6. Packet analysis and network operations case studies.
7. Read-only network automation and evidence-based diagnosis.
8. An integrated campus/branch capstone and revision.

The [16-week roadmap](docs/16-week-roadmap.csv) is a proposed sequence, adjusted around the course. It is not a list of completed projects or a substitute for the full exam syllabus.

## First lab design

![Planned topology with two Cisco 2960 switches, VLAN 10 and VLAN 20 hosts, and an 802.1Q trunk. This is a design drawing, not execution evidence.](projects/01-vlan-troubleshooting/Planned-VLAN-Topology.png)

## How I will document completed labs

Each completed project will include the problem, environment, topology, addressing, sanitized configurations, expected and observed tests, troubleshooting notes, and reproduction steps. Deliberately injected faults will be identified as such. Screenshots and measured outcomes will come from the actual lab.

## Exam alignment

Cisco announces CCNA v2.0 testing from **3 February 2027**, during the planned course period. Preparation for an exam after the course should match the applicable blueprint.

- [Cisco CCNA certification and transition dates](https://www.cisco.com/site/us/en/learn/training-certifications/certifications/enterprise/ccna/index.html)
- [Official CCNA v2.0 exam topics](https://learningcontent.cisco.com/documents/marketing/exam-topics/200-301_CCNA_v2.0_Exam_Topics_PDF.pdf)

## Tool validation

The offline preparation utility was checked with:

```text
python -B -m unittest discover -s automation -p 'test_*.py' -v
```

Nine focused tests passed on 17 December 2026. They cover evidence requirements, post length, stale artifacts, future scheduling, spacing, weekly limits, and repeated planning. This validates the preparation code; it does not establish that the Cisco lab has been executed.

## Sharing boundaries

Only publish lab material you are allowed to share. Exclude passwords, tokens, private infrastructure details, vendor OS images, and unpublished working records. The original Packet Tracer lab file can be added after it is built and tested.
