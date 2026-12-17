# Project 01: department VLANs and trunk troubleshooting

**Status: planned lab. Not executed or validated on a Cisco device or simulator in this package.** Reference configurations are starting material. Record your own device model, version and observed results before publishing a completed-lab claim.

## Objective

Build two departments across two switches. Confirm that hosts in the same VLAN can communicate across the trunk. Deliberately remove VLAN 20 from one end's allowed list, investigate the resulting connectivity fault, and restore service. Keep this initial exercise at Layer 2; add inter-VLAN routing in a later extension.

## Intended environment

- Cisco Packet Tracer with two 2960 switches and four PCs, or equivalent isolated training equipment.
- Switch names: SW1 and SW2.
- Trunk: SW1 Gi0/1 to SW2 Gi0/1.
- Each switch uses Fa0/1 for a VLAN 10 PC and Fa0/2 for a VLAN 20 PC.
- Device naming varies; adjust interface names to your selected model.
- No router and no default gateway are used in this exercise. Native VLAN 1 remains consistent on both trunk ends; only VLANs 10 and 20 are selected for user traffic. Do not connect this exercise to a production network.

## Addressing and cabling

| Host | Address | Mask | Access port | VLAN | Gateway |
| --- | --- | --- | --- | --- | --- |
| PC-A | 192.168.10.11 | 255.255.255.0 | SW1 Fa0/1 | 10, STAFF | Leave blank |
| PC-B | 192.168.20.11 | 255.255.255.0 | SW1 Fa0/2 | 20, STUDENTS | Leave blank |
| PC-C | 192.168.10.12 | 255.255.255.0 | SW2 Fa0/1 | 10, STAFF | Leave blank |
| PC-D | 192.168.20.12 | 255.255.255.0 | SW2 Fa0/2 | 20, STUDENTS | Leave blank |

Use the supplied topology image as a design drawing. It is not a Packet Tracer screenshot and does not demonstrate successful tests.

## Build the baseline

1. Place and cable the devices. Use Packet Tracer's automatic cable selection if helpful.
2. Set the PCs' static addresses and masks exactly as in the table; leave the gateway field blank.
3. On a fresh lab switch, apply the appropriate `configs/SW1-reference.txt` or `configs/SW2-reference.txt`. Inspect each command before applying it. Don't overwrite an existing device's configuration.
4. Check that both VLANs exist, access ports have the intended membership, and Gi0/1 is a trunk on each switch.
5. After link and spanning-tree convergence, run the baseline tests. The first ping may involve address resolution; record observations and repeat rather than treating one initial lost packet as a diagnosed fault.

Reference configurations use static access/trunk mode and explicitly allow VLANs 10 and 20. Cisco documents these VLAN and trunk controls in its Catalyst 2960 guide: https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960/software/release/15-2_1_e/configuration/guide/2960_scg/swvlan.html

## Verification commands

On each switch, capture actual output from:

```text
show vlan brief
show interfaces trunk
show interfaces gigabitEthernet0/1 switchport
show mac address-table
show running-config
```

If a device rejects a command, note the version and use its supported equivalent. On PC-A, test `ping 192.168.10.12`. On PC-B, test `ping 192.168.20.12`.

Before introducing a fault, same-VLAN communication across the trunk is expected to work. Communication between VLAN 10 and VLAN 20 is expected to fail because this design includes no routing. That failure does not prove an ACL or a production security policy; it simply reflects the boundaries of this Layer 2 exercise.

## Introduce one controlled fault

On **SW1 only**, after recording a successful baseline:

```text
enable
configure terminal
interface gigabitEthernet0/1
switchport trunk allowed vlan remove 20
end
```

Repeat the PC-A to PC-C and PC-B to PC-D tests. Inspect both switches instead of assuming that matching host addresses prove the trunk is correct. Keep the raw before/after trunk output and describe exactly which traffic is affected.

Questions to answer:

- Are the host interfaces up and in the correct VLANs?
- Are VLANs 10 and 20 created on both switches?
- Does Gi0/1 show trunking?
- Which VLANs are allowed at each end, and which are active/forwarding?
- What evidence points to the trunk list instead of an IP addressing fault?

## Restore and retest

On SW1:

```text
enable
configure terminal
interface gigabitEthernet0/1
switchport trunk allowed vlan add 20
end
```

Repeat the full baseline matrix, including the still-unrouted cross-VLAN test. Capture the fixed trunk output. Save the corrected configuration with `copy running-config startup-config` after checking that the device is in the intended state. When prompted for a destination filename, accept the default if appropriate for your lab.

## Test matrix

Expected outcomes describe the design. The observed column is intentionally marked "Not run" pending your experiment. See `test-matrix.csv` for a file you can edit.

| Stage | Test | Expected | Observed |
| --- | --- | --- | --- |
| Baseline | PC-A to PC-C | Reachable | Not run |
| Baseline | PC-B to PC-D | Reachable | Not run |
| Baseline | PC-A to PC-B | Not reachable without routing | Not run |
| Fault present | PC-A to PC-C | Reachable | Not run |
| Fault present | PC-B to PC-D | Not reachable across this trunk | Not run |
| After restoration | PC-A to PC-C | Reachable | Not run |
| After restoration | PC-B to PC-D | Reachable | Not run |
| After restoration | PC-A to PC-B | Still not reachable without routing | Not run |

For each observation, record date/time, source and destination, actual result, and evidence filename. A passing test means the observation matches the expected behavior; an expected-deny test may pass when connectivity fails.

## Evidence to save

- Your own original Packet Tracer `.pkt` file, if the project is yours to share.
- A screenshot of your built topology with legible labels.
- Baseline, fault and fixed command-output text.
- Actual ping results, the filled test matrix, and the final device configurations.
- A short root-cause explanation in your own words.

The `evidence/` folder starts empty. No generated success outputs are included. Sanitize real device details before publication.

## Explain it in an interview

1. Why must the same VLAN be available across both switches?
2. How does a trunk differ from an access port?
3. Why can the trunk remain physically up while one department loses connectivity?
4. Why doesn't the repair enable cross-VLAN communication?
5. What further tests would you add before expanding this design?

## Extensions after the first experiment

- Add a router or Layer 3 switch and explicitly design inter-VLAN communication.
- Introduce an access-port VLAN mismatch as a separate experiment.
- Add LACP and redundant links in a new milestone; record which assumptions change.
- Add a management VLAN and secure administrative access on a suitable device.

Keep each extension's results separate from the original baseline. The goal is a reproducible explanation, not a long list of commands.
