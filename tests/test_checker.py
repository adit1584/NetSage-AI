"""Unit tests for DeterministicRuleChecker (src/checker.py)."""
import pytest
from src.checker import DeterministicRuleChecker


@pytest.fixture
def checker():
    return DeterministicRuleChecker()


def test_check_admin_down_interface(checker):
    show_output = (
        "R1# show ip interface brief\n"
        "Interface              IP-Address      OK? Method Status                Protocol\n"
        "GigabitEthernet0/0.10  192.168.10.1    YES manual up                    up\n"
        "GigabitEthernet0/0.30  192.168.30.1    YES manual administratively down line protocol is down\n"
    )
    result = checker.run_checks(show_output)
    assert result.status == "ERRORS_DETECTED"
    assert "GigabitEthernet0/0.30" in result.summary
    assert any("no shutdown" in step for step in result.suggested_fix)
    assert result.osi_layer == "Layer 3"


def test_check_native_vlan_mismatch(checker):
    show_output = (
        "%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet0/1 (10), "
        "with Switch2 GigabitEthernet0/1 (20).\n"
    )
    result = checker.run_checks(show_output)
    assert result.status == "ERRORS_DETECTED"
    assert result.osi_layer == "Layer 2"
    assert "Native VLAN mismatch" in result.summary
    assert any("switchport trunk native vlan" in step for step in result.suggested_fix)


def test_check_duplicate_ip(checker):
    show_output = (
        "%SYS-3-IP_DUP: Duplicate IP address 192.168.1.50 on GigabitEthernet0/0, sourced by 0050.7966.6802\n"
    )
    result = checker.run_checks(show_output)
    assert result.status == "ERRORS_DETECTED"
    assert "192.168.1.50" in result.summary
    assert result.osi_layer == "Layer 3"


def test_check_missing_default_route(checker):
    show_output = (
        "Branch-R1# show ip route\n"
        "Gateway of last resort is not set\n"
        "C 10.0.0.0 is directly connected, GigabitEthernet0/0\n"
        "% Network not in table\n"
    )
    result = checker.run_checks(show_output, symptom="cannot browse internet")
    assert result.status == "ERRORS_DETECTED"
    assert "Gateway of last resort" in result.summary
    assert any("ip route 0.0.0.0 0.0.0.0" in step for step in result.suggested_fix)


def test_check_nat_missing_overload(checker):
    show_output = (
        "R1# show running-config | include ip nat\n"
        "ip nat inside source list 1 interface GigabitEthernet0/0/1\n"
    )
    result = checker.run_checks(show_output)
    assert result.status == "ERRORS_DETECTED"
    assert "overload" in result.summary.lower()
    assert any("overload" in step for step in result.suggested_fix)


def test_check_err_disabled_port_security(checker):
    show_output = (
        "SW-CONF# show interfaces FastEthernet0/1\n"
        "FastEthernet0/1 is down, line protocol is down (err-disabled)\n"
        "SW-CONF# show port-security interface FastEthernet0/1\n"
        "Security Violation Count: 1\n"
    )
    result = checker.run_checks(show_output)
    assert result.status == "ERRORS_DETECTED"
    assert result.osi_layer == "Layer 2"
    assert "err-disabled" in result.summary.lower()


def test_check_clean_output(checker):
    show_output = (
        "Router# show ip interface brief\n"
        "GigabitEthernet0/0  192.168.1.1  YES manual up  up\n"
        "GigabitEthernet0/1  10.0.0.1     YES manual up  up\n"
    )
    result = checker.run_checks(show_output)
    assert result.status == "CLEAN"
    assert len(result.matched_rules) == 0
