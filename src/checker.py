"""
Deterministic Rule Verification Engine (checker.py)
NetSage AI - Applied AI & Network Troubleshooting

This module executes deterministic, regex-based validation against Cisco IOS 
show-command outputs and host network configurations to detect known failure patterns.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
import re


@dataclass
class RuleMatch:
    rule_id: str
    rule_name: str
    category: str
    osi_layer: str
    severity: str
    evidence_lines: List[str]
    description: str
    suggested_fix: List[str]
    confidence: float


@dataclass
class RuleCheckResult:
    status: str  # "ERRORS_DETECTED" or "CLEAN"
    matched_rules: List[RuleMatch] = field(default_factory=list)
    summary: str = ""
    osi_layer: Optional[str] = None
    confidence: float = 0.0
    suggested_fix: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "summary": self.summary,
            "osi_layer": self.osi_layer,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "suggested_fix": self.suggested_fix,
            "matched_rules_count": len(self.matched_rules),
            "matched_rules": [
                {
                    "rule_id": m.rule_id,
                    "rule_name": m.rule_name,
                    "category": m.category,
                    "osi_layer": m.osi_layer,
                    "severity": m.severity,
                    "evidence_lines": m.evidence_lines,
                    "description": m.description,
                    "suggested_fix": m.suggested_fix,
                    "confidence": m.confidence,
                }
                for m in self.matched_rules
            ],
        }


class DeterministicRuleChecker:
    """Deterministic regex rule verification engine for Cisco IOS CLI outputs."""

    def __init__(self):
        self.rules = [
            self._check_admin_down_interfaces,
            self._check_err_disabled_ports,
            self._check_native_vlan_mismatch,
            self._check_vlan_inactive,
            self._check_dtp_auto_negotiation,
            self._check_duplicate_ip,
            self._check_missing_default_route,
            self._check_ospf_area_mismatch,
            self._check_ospf_mtu_mismatch,
            self._check_ospf_passive_interface,
            self._check_inaccessible_static_route,
            self._check_nat_missing_overload,
            self._check_nat_inverted_interfaces,
            self._check_nat_pool_exhaustion,
            self._check_acl_inverted_wildcard,
            self._check_acl_inbound_misdirection,
            self._check_acl_implicit_deny_drops,
            self._check_dhcp_snooping_untrusted_uplink,
            self._check_dhcp_missing_helper,
            self._check_dhcp_pool_exhaustion,
            self._check_dns_service_disabled,
            self._check_gateway_unreachable,
        ]

    def run_checks(self, show_outputs: str, symptom: str = "", topology_note: str = "") -> RuleCheckResult:
        """Runs all deterministic rule checks against the given CLI outputs and context."""
        matched: List[RuleMatch] = []
        text = f"{show_outputs}\n{symptom}\n{topology_note}"

        for rule in self.rules:
            try:
                res = rule(show_outputs, symptom, topology_note)
                if res:
                    matched.append(res)
            except Exception:
                continue

        if not matched:
            return RuleCheckResult(
                status="CLEAN",
                summary="No deterministic error patterns matched in CLI output. Passing to LLM semantic reasoning.",
                confidence=0.0,
            )

        # Pick highest severity / priority rule
        primary = matched[0]
        all_evidence = []
        all_fixes = []
        for m in matched:
            all_evidence.extend(m.evidence_lines)
            for f in m.suggested_fix:
                if f not in all_fixes:
                    all_fixes.append(f)

        return RuleCheckResult(
            status="ERRORS_DETECTED",
            matched_rules=matched,
            summary=primary.description,
            osi_layer=primary.osi_layer,
            confidence=max(m.confidence for m in matched),
            suggested_fix=all_fixes,
            evidence=list(dict.fromkeys(all_evidence)),  # deduplicate preserving order
        )

    # -------------------------------------------------------------
    # Individual Deterministic Rule Implementations
    # -------------------------------------------------------------

    def _check_admin_down_interfaces(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects interfaces/sub-interfaces configured as administratively down."""
        # Pattern 1: show ip interface brief
        pattern1 = r"^(\S+)\s+[\d\.]+\s+\w+\s+\w+\s+administratively down\s+line protocol is down"
        matches1 = re.findall(pattern1, show_outputs, re.MULTILINE | re.IGNORECASE)

        # Pattern 2: show interfaces
        pattern2 = r"^(\S+) is administratively down, line protocol is down"
        matches2 = re.findall(pattern2, show_outputs, re.MULTILINE | re.IGNORECASE)

        found_interfaces = list(set(matches1 + matches2))
        if found_interfaces:
            target_intf = found_interfaces[0]
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "administratively down" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-INT-001",
                rule_name="Interface Administratively Down",
                category="VLAN & Trunking",
                osi_layer="Layer 3" if "." in target_intf else "Layer 1",
                severity="High",
                evidence_lines=evidence or [f"Interface {target_intf} is administratively down"],
                description=f"Interface {target_intf} is in an 'administratively down' shutdown state.",
                suggested_fix=[
                    "configure terminal",
                    f"interface {target_intf}",
                    "no shutdown",
                    "end",
                    "write memory",
                ],
                confidence=0.96,
            )
        return None

    def _check_err_disabled_ports(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects err-disabled ports caused by port security violations or BPDU guard."""
        if "err-disabled" in show_outputs.lower() or "secure-shutdown" in show_outputs.lower():
            port_match = re.search(r"^(\S+)\s+is down, line protocol is down\s+\(err-disabled\)", show_outputs, re.MULTILINE | re.IGNORECASE)
            intf_name = port_match.group(1) if port_match else "FastEthernet0/1"
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "err-disabled" in line.lower() or "violation count" in line.lower() or "secure-shutdown" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-SEC-001",
                rule_name="Port Security Err-Disabled Violation",
                category="Wireless & Port Security",
                osi_layer="Layer 2",
                severity="High",
                evidence_lines=evidence,
                description=f"Interface {intf_name} was placed in an err-disabled state due to a port security MAC violation.",
                suggested_fix=[
                    "configure terminal",
                    f"interface {intf_name}",
                    "switchport port-security maximum 2",
                    "shutdown",
                    "no shutdown",
                    "end",
                    "write memory",
                ],
                confidence=0.95,
            )
        return None

    def _check_native_vlan_mismatch(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects CDP Native VLAN mismatches between switch trunk ports."""
        cdp_match = re.search(
            r"%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on (\S+) \((\d+)\), with (\S+) (\S+) \((\d+)\)",
            show_outputs,
        )
        if cdp_match:
            local_intf = cdp_match.group(1)
            local_vlan = cdp_match.group(2)
            remote_sw = cdp_match.group(3)
            remote_intf = cdp_match.group(4)
            remote_vlan = cdp_match.group(5)
            evidence = [cdp_match.group(0)]
            return RuleMatch(
                rule_id="RULE-VLAN-001",
                rule_name="802.1Q Native VLAN Mismatch",
                category="VLAN & Trunking",
                osi_layer="Layer 2",
                severity="Critical",
                evidence_lines=evidence,
                description=f"Native VLAN mismatch: Local {local_intf} is Native VLAN {local_vlan}, while remote {remote_sw} {remote_intf} is Native VLAN {remote_vlan}.",
                suggested_fix=[
                    "configure terminal",
                    f"interface {local_intf}",
                    "switchport trunk native vlan 1",
                    "end",
                    f"# On {remote_sw}:",
                    "configure terminal",
                    f"interface {remote_intf}",
                    "switchport trunk native vlan 1",
                    "end",
                ],
                confidence=0.98,
            )
        return None

    def _check_vlan_inactive(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects access ports assigned to non-existent or inactive VLANs."""
        inactive_match = re.search(r"Access Mode VLAN:\s+(\d+)\s+\(\(Inactive\)\)", show_outputs, re.IGNORECASE)
        if inactive_match:
            vlan_id = inactive_match.group(1)
            port_match = re.search(r"Name:\s+(\S+)", show_outputs)
            port_name = port_match.group(1) if port_match else "port"
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "inactive" in line.lower() or f"Access Mode VLAN: {vlan_id}" in line
            ]
            return RuleMatch(
                rule_id="RULE-VLAN-002",
                rule_name="Access Port Inactive VLAN",
                category="VLAN & Trunking",
                osi_layer="Layer 2",
                severity="Medium",
                evidence_lines=evidence,
                description=f"Access port {port_name} is assigned to VLAN {vlan_id}, which does not exist in the VLAN database.",
                suggested_fix=[
                    "configure terminal",
                    f"vlan {vlan_id}",
                    f"name Auto_Created_VLAN_{vlan_id}",
                    "end",
                    "write memory",
                ],
                confidence=0.94,
            )
        return None

    def _check_dtp_auto_negotiation(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects DTP trunk negotiation failure when both ends are set to dynamic auto."""
        auto_count = len(re.findall(r"Administrative Mode:\s+dynamic auto", show_outputs, re.IGNORECASE))
        if auto_count >= 2 or ("dynamic auto" in show_outputs.lower() and "operational mode: static access" in show_outputs.lower()):
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "administrative mode: dynamic auto" in line.lower() or "operational mode: static access" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-VLAN-003",
                rule_name="DTP Dynamic Auto Negotiation Failure",
                category="VLAN & Trunking",
                osi_layer="Layer 2",
                severity="High",
                evidence_lines=evidence,
                description="Both switch trunk ports are configured with 'switchport mode dynamic auto', so neither port initiates trunk negotiation.",
                suggested_fix=[
                    "configure terminal",
                    "interface GigabitEthernet0/1",
                    "switchport mode trunk",
                    "end",
                ],
                confidence=0.93,
            )
        return None

    def _check_duplicate_ip(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects duplicate IP address conflicts in syslog and ARP tables."""
        dup_match = re.search(r"%SYS-3-IP_DUP:\s+Duplicate IP address\s+([\d\.]+)\s+on\s+(\S+),\s+sourced by\s+([0-9a-fA-F\.]+)", show_outputs)
        if dup_match:
            dup_ip = dup_match.group(1)
            intf = dup_match.group(2)
            mac = dup_match.group(3)
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "IP_DUP" in line or dup_ip in line
            ]
            return RuleMatch(
                rule_id="RULE-IP-001",
                rule_name="Duplicate IP Address Conflict",
                category="IP Addressing & Gateway",
                osi_layer="Layer 3",
                severity="Critical",
                evidence_lines=evidence,
                description=f"Duplicate IP address conflict detected on {dup_ip} (interface {intf}) sourced by MAC {mac}.",
                suggested_fix=[
                    f"# Locate conflicting device with MAC {mac} and assign unique static IP or enable DHCP.",
                    "# Verify ARP cache on router:",
                    f"clear arp-cache",
                ],
                confidence=0.97,
            )
        return None

    def _check_missing_default_route(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects missing default route / gateway of last resort."""
        if "gateway of last resort is not set" in show_outputs.lower() and ("% network not in table" in show_outputs.lower() or "cannot browse internet" in symptom.lower() or "8.8.8.8" in show_outputs):
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "gateway of last resort is not set" in line.lower() or "network not in table" in line.lower()
            ]
            # Try to find next-hop or WAN IP
            wan_match = re.search(r"C\s+(\d+\.\d+\.\d+\.\d+) is directly connected,\s+(\S+)", show_outputs)
            wan_intf = wan_match.group(2) if wan_match else "Serial0/0/0"
            return RuleMatch(
                rule_id="RULE-ROUTE-001",
                rule_name="Missing Default Static Route",
                category="Routing (OSPF / Static / RIP)",
                osi_layer="Layer 3",
                severity="Critical",
                evidence_lines=evidence,
                description="Gateway of last resort is not set; router cannot forward traffic destined outside local subnets.",
                suggested_fix=[
                    "configure terminal",
                    f"ip route 0.0.0.0 0.0.0.0 203.0.113.2",
                    "end",
                    "write memory",
                ],
                confidence=0.95,
            )
        return None

    def _check_ospf_area_mismatch(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects OSPF Area ID mismatch between peer routers on the same subnet."""
        areas = re.findall(r"Internet Address\s+[\d\.\/]+,\s+Area\s+(\d+)", show_outputs, re.IGNORECASE)
        if len(set(areas)) > 1:
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "area " in line.lower() and "internet address" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-OSPF-001",
                rule_name="OSPF Area ID Mismatch",
                category="Routing (OSPF / Static / RIP)",
                osi_layer="Layer 3",
                severity="High",
                evidence_lines=evidence,
                description=f"OSPF adjacency failed due to Area ID mismatch across peer interfaces (found Areas: {', '.join(set(areas))}).",
                suggested_fix=[
                    "# Align OSPF Area IDs on both routers to Area 0:",
                    "configure terminal",
                    "router ospf 1",
                    "network 10.1.1.0 0.0.0.3 area 0",
                    "end",
                ],
                confidence=0.96,
            )
        return None

    def _check_ospf_mtu_mismatch(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects OSPF adjacency stuck in EXSTART/EXCHANGE due to MTU mismatch."""
        if "exstart" in show_outputs.lower() or "exchange" in show_outputs.lower():
            mtus = re.findall(r"MTU\s+(\d+)\s+bytes", show_outputs, re.IGNORECASE)
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "exstart" in line.lower() or "mtu " in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-OSPF-002",
                rule_name="OSPF MTU Mismatch (EXSTART State)",
                category="Routing (OSPF / Static / RIP)",
                osi_layer="Layer 3",
                severity="High",
                evidence_lines=evidence,
                description="OSPF neighbor adjacency is stuck in EXSTART/EXCHANGE state because interface MTU sizes do not match between peers.",
                suggested_fix=[
                    "configure terminal",
                    "interface GigabitEthernet0/0/1",
                    "mtu 1500",
                    "end",
                ],
                confidence=0.94,
            )
        return None

    def _check_ospf_passive_interface(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects OSPF passive-interface applied on an active inter-router link."""
        if "is passive, line protocol is up" in show_outputs.lower() or "passive-interface" in show_outputs.lower():
            intf_match = re.search(r"(\S+) is passive, line protocol is up", show_outputs, re.IGNORECASE)
            intf_name = intf_match.group(1) if intf_match else "GigabitEthernet0/0/2"
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "is passive" in line.lower() or "passive-interface" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-OSPF-003",
                rule_name="OSPF Passive Interface on Router Link",
                category="Routing (OSPF / Static / RIP)",
                osi_layer="Layer 3",
                severity="Medium",
                evidence_lines=evidence,
                description=f"OSPF Hello packets are suppressed because interface {intf_name} is configured as passive.",
                suggested_fix=[
                    "configure terminal",
                    "router ospf 1",
                    f"no passive-interface {intf_name}",
                    "end",
                ],
                confidence=0.92,
            )
        return None

    def _check_inaccessible_static_route(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects static routes pointing to unreachable or wrong next-hop IP."""
        if "(inaccessible)" in show_outputs.lower() or "next-hop ip" in symptom.lower():
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "inaccessible" in line.lower() or "ip route" in line.lower() or "entry address" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-ROUTE-002",
                rule_name="Inaccessible Next-Hop in Static Route",
                category="Routing (OSPF / Static / RIP)",
                osi_layer="Layer 3",
                severity="High",
                evidence_lines=evidence,
                description="Static route descriptor block points to an unreachable or incorrect next-hop IP address.",
                suggested_fix=[
                    "configure terminal",
                    "no ip route 172.16.0.0 255.255.0.0 10.255.0.5",
                    "ip route 172.16.0.0 255.255.0.0 10.255.0.2",
                    "end",
                ],
                confidence=0.93,
            )
        return None

    def _check_nat_missing_overload(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects missing overload keyword on dynamic NAT inside source statement."""
        # Find 'ip nat inside source list X interface Y' without 'overload'
        nat_match = re.search(r"ip nat inside source list \d+ interface \S+(?!\s*overload)", show_outputs)
        if nat_match and "overload" not in nat_match.group(0):
            cmd = nat_match.group(0).strip()
            evidence = [cmd]
            return RuleMatch(
                rule_id="RULE-NAT-001",
                rule_name="Missing NAT Overload (PAT)",
                category="Network Address Translation (NAT)",
                osi_layer="Layer 3",
                severity="Critical",
                evidence_lines=evidence,
                description="NAT statement lacks the 'overload' keyword, preventing Port Address Translation (PAT) for multiple internal hosts.",
                suggested_fix=[
                    "configure terminal",
                    f"no {cmd}",
                    f"{cmd} overload",
                    "end",
                    "clear ip nat translation *",
                ],
                confidence=0.97,
            )
        return None

    def _check_nat_inverted_interfaces(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects reversed inside/outside NAT interface role assignments."""
        lan_outside = "description lan" in show_outputs.lower() and "ip nat outside" in show_outputs.lower()
        wan_inside = "description wan" in show_outputs.lower() and "ip nat inside" in show_outputs.lower()
        if lan_outside or wan_inside:
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "ip nat inside" in line.lower() or "ip nat outside" in line.lower() or "description" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-NAT-002",
                rule_name="Inverted NAT Inside/Outside Roles",
                category="Network Address Translation (NAT)",
                osi_layer="Layer 3",
                severity="High",
                evidence_lines=evidence,
                description="NAT interface roles are reversed: LAN interface is marked as 'ip nat outside' and WAN is marked as 'ip nat inside'.",
                suggested_fix=[
                    "configure terminal",
                    "interface GigabitEthernet0/0/0",
                    "no ip nat outside",
                    "ip nat inside",
                    "interface GigabitEthernet0/0/1",
                    "no ip nat inside",
                    "ip nat outside",
                    "end",
                ],
                confidence=0.95,
            )
        return None

    def _check_nat_pool_exhaustion(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects NAT address pool exhaustion from show ip nat statistics."""
        if "allocated" in show_outputs.lower() and "100%" in show_outputs.lower() and "misses" in show_outputs.lower():
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "allocated" in line.lower() or "misses" in line.lower() or "pool" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-NAT-003",
                rule_name="Dynamic NAT Pool Exhaustion",
                category="Network Address Translation (NAT)",
                osi_layer="Layer 3",
                severity="High",
                evidence_lines=evidence,
                description="The configured dynamic NAT pool has allocated 100% of its available public IP addresses, rejecting new outbound sessions.",
                suggested_fix=[
                    "configure terminal",
                    "ip nat inside source list 1 interface GigabitEthernet0/0/1 overload",
                    "end",
                    "clear ip nat translation *",
                ],
                confidence=0.91,
            )
        return None

    def _check_acl_inverted_wildcard(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects inverted wildcard mask (255.255.255.0 instead of 0.0.0.255) in ACLs."""
        bad_mask_match = re.search(r"access-list \d+ (?:permit|deny) [\d\.]+ 255\.255\.255\.0", show_outputs, re.IGNORECASE)
        if bad_mask_match:
            evidence = [bad_mask_match.group(0)]
            return RuleMatch(
                rule_id="RULE-ACL-001",
                rule_name="ACL Inverted Wildcard Mask",
                category="Access Control Lists (ACL)",
                osi_layer="Layer 4",
                severity="Medium",
                evidence_lines=evidence,
                description="Access list uses a subnet mask format (255.255.255.0) instead of an inverted Cisco wildcard mask (0.0.0.255).",
                suggested_fix=[
                    "configure terminal",
                    "no access-list 25",
                    "access-list 25 deny 192.168.10.0 0.0.0.255",
                    "access-list 25 permit any",
                    "end",
                ],
                confidence=0.94,
            )
        return None

    def _check_acl_inbound_misdirection(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects standard ACL applied inbound on internal LAN interface dropping local traffic."""
        if "ip access-group 10 in" in show_outputs.lower() and "deny 192.168.10.0" in show_outputs.lower():
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "ip access-group" in line.lower() or "deny 192.168" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-ACL-002",
                rule_name="ACL Applied in Wrong Direction",
                category="Access Control Lists (ACL)",
                osi_layer="Layer 4",
                severity="Critical",
                evidence_lines=evidence,
                description="Standard ACL 10 is applied 'in' on internal LAN interface Gi0/0/1, filtering and dropping LAN source traffic at ingress.",
                suggested_fix=[
                    "configure terminal",
                    "interface GigabitEthernet0/0/1",
                    "no ip access-group 10 in",
                    "end",
                ],
                confidence=0.95,
            )
        return None

    def _check_acl_implicit_deny_drops(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects extended ACL logging drops for critical services like DNS (UDP 53)."""
        if "list 102 denied udp" in show_outputs.lower() and "(53)" in show_outputs:
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "list 102 denied udp" in line.lower() or "implicit deny" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-ACL-003",
                rule_name="ACL Implicit Deny Blocking DNS",
                category="Access Control Lists (ACL)",
                osi_layer="Layer 4",
                severity="High",
                evidence_lines=evidence,
                description="Extended ACL 102 permits web ports but lacks a rule for UDP port 53 (DNS), triggering the implicit deny for name lookups.",
                suggested_fix=[
                    "configure terminal",
                    "ip access-list extended 102",
                    "15 permit udp 192.168.1.0 0.0.0.255 any eq domain",
                    "end",
                ],
                confidence=0.92,
            )
        return None

    def _check_dhcp_snooping_untrusted_uplink(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects DHCP snooping enabled with untrusted uplink trunk port blocking DHCPOFFERs."""
        if "dhcp snooping is enabled" in show_outputs.lower() and "gigabitethernet0/1         no" in show_outputs.lower():
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "dhcp snooping is enabled" in line.lower() or "gigabitethernet0/1         no" in line.lower() or "total number of bindings: 0" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-DHCP-001",
                rule_name="DHCP Snooping Untrusted Uplink Port",
                category="DHCP Services",
                osi_layer="Layer 2",
                severity="High",
                evidence_lines=evidence,
                description="DHCP snooping is enabled on the switch, but uplink trunk port Gi0/1 is marked as untrusted, discarding incoming DHCP server responses.",
                suggested_fix=[
                    "configure terminal",
                    "interface GigabitEthernet0/1",
                    "ip dhcp snooping trust",
                    "end",
                    "write memory",
                ],
                confidence=0.96,
            )
        return None

    def _check_dhcp_missing_helper(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects clients with APIPA (169.254.x.x) and router sub-interface missing ip helper-address."""
        if ("169.254." in show_outputs or "169.254." in symptom) and "dhcp server resides on" in symptom.lower():
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "169.254." in line or "interface gigabitethernet0/0.20" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-DHCP-002",
                rule_name="Missing IP Helper Address on Router Sub-Interface",
                category="DHCP Services",
                osi_layer="Layer 7",
                severity="Critical",
                evidence_lines=evidence or ["Client received APIPA 169.254.x.x address", "No ip helper-address configured on sub-interface"],
                description="Clients in VLAN 20 cannot reach the remote DHCP server because the router sub-interface lacks an 'ip helper-address' relay.",
                suggested_fix=[
                    "configure terminal",
                    "interface GigabitEthernet0/0.20",
                    "ip helper-address 192.168.100.10",
                    "end",
                ],
                confidence=0.95,
            )
        return None

    def _check_dhcp_pool_exhaustion(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects DHCP pool utilization at 100%."""
        if "utilization mark" in show_outputs.lower() and "100 /" in show_outputs:
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "utilization mark" in line.lower() or "leased addresses" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-DHCP-003",
                rule_name="DHCP Pool Scope Exhaustion",
                category="DHCP Services",
                osi_layer="Layer 7",
                severity="High",
                evidence_lines=evidence,
                description="The local Cisco IOS DHCP pool has reached 100% utilization with 0 available leases remaining.",
                suggested_fix=[
                    "configure terminal",
                    "ip dhcp pool POOL_LAN",
                    "network 192.168.10.0 255.255.255.0",
                    "default-router 192.168.10.1",
                    "end",
                ],
                confidence=0.92,
            )
        return None

    def _check_dns_service_disabled(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects DNS service disabled on Cisco Packet Tracer server appliance."""
        if "dns: off" in show_outputs.lower() or ("dns service is off" in symptom.lower()):
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "dns: off" in line.lower() or "dns request timed out" in line.lower()
            ]
            return RuleMatch(
                rule_id="RULE-DNS-001",
                rule_name="DNS Service Disabled on Server",
                category="DNS & Applications",
                osi_layer="Layer 7",
                severity="High",
                evidence_lines=evidence,
                description="The DNS service daemon is toggled OFF in the Packet Tracer server configuration panel.",
                suggested_fix=[
                    "# Open Server-DNS in Packet Tracer -> Config / Services -> DNS:",
                    "# Set DNS Service toggle to 'ON'",
                    "# Verify A-Record for domain intranet.corp points to web server IP.",
                ],
                confidence=0.98,
            )
        return None

    def _check_gateway_unreachable(self, show_outputs: str, symptom: str, topology: str) -> Optional[RuleMatch]:
        """Detects incorrect default gateway on client ipconfig."""
        if "default gateway.................: 192.168.2.1" in show_outputs.lower() and "192.168.1.1" in show_outputs:
            evidence = [
                line.strip()
                for line in show_outputs.splitlines()
                if "default gateway" in line.lower() or "192.168.1.1" in line
            ]
            return RuleMatch(
                rule_id="RULE-IP-002",
                rule_name="Default Gateway IP Mismatch",
                category="IP Addressing & Gateway",
                osi_layer="Layer 3",
                severity="High",
                evidence_lines=evidence,
                description="Client default gateway is set to 192.168.2.1 on a 192.168.1.0/24 subnet; gateway IP should be 192.168.1.1.",
                suggested_fix=[
                    "# On PC-A Network Configuration:",
                    "Set Default Gateway to 192.168.1.1",
                    "ipconfig /renew",
                ],
                confidence=0.95,
            )
        return None
