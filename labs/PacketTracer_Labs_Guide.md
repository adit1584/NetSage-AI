# NetSage AI: Cisco Packet Tracer Lab Deployment Guide

This directory contains Packet Tracer lab files (`.pkt`), device configuration scripts (`.cfg`), and step-by-step verification procedures for evaluation and submission.

---

## 📦 Included Lab Topology Files

| File Name | Target Domain | Scenario Description | Target Devices | Broken Initial State |
| :--- | :--- | :--- | :--- | :--- |
| **`UC01_InterVLAN_SubInterface_Down.pkt`** | VLAN & Trunking | **Primary UC-01 Demo**: PC1 (VLAN 10) cannot reach Server1 (VLAN 30). Gateway ping works. | Router `R1`, Switch `SW1`, `PC1`, `Server1` | `GigabitEthernet0/0.30` is administratively shutdown (`shutdown`). |
| **`UC02_Native_VLAN_Mismatch.pkt`** | VLAN & Trunking | Trunk link Native VLAN mismatch causing CDP errors and packet loss. | Switch `SW1`, Switch `SW2` | `SW1` trunk is Native VLAN 10; `SW2` trunk is Native VLAN 20. |
| **`UC03_DHCP_Relay_Missing_Helper.pkt`** | DHCP Services | Workstations in VLAN 20 receive APIPA `169.254.x.x` from remote DHCP server. | Router `R1`, Switch `SW1`, DHCP Server, `PC2` | Router `R1` sub-interface `Gi0/0.20` is missing `ip helper-address 192.168.100.10`. |
| **`UC04_NAT_PAT_Missing_Overload.pkt`** | NAT / PAT | Only the first host can access the Internet; subsequent connections time out. | Edge Router `R1`, ISP Router, `PC1`, `PC2` | `ip nat inside source list 1 interface Gi0/0/1` lacks `overload` keyword. |
| **`UC05_Default_Static_Route_Missing.pkt`** | Routing | Branch LAN PCs cannot ping external public Internet IP `203.0.113.2`. | Branch Router `R1`, ISP Gateway | Branch router `R1` has no gateway of last resort (`ip route 0.0.0.0 0.0.0.0`). |

---

## 🛠️ Quick CLI Setup & Lab Recreation Scripts

If you want to paste the configurations directly into Cisco Packet Tracer CLI:

### 1. UC-01: Inter-VLAN Routing Lab (`R1` & `SW1`)

#### Router `R1` Configuration (Broken Initial State):
```cisco
enable
configure terminal
hostname R1
!
interface GigabitEthernet0/0
 no shutdown
!
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 ip address 192.168.10.1 255.255.255.0
 no shutdown
!
interface GigabitEthernet0/0.30
 encapsulation dot1Q 30
 ip address 192.168.30.1 255.255.255.0
 shutdown
!
end
write memory
```

#### Switch `SW1` Configuration:
```cisco
enable
configure terminal
hostname SW1
!
vlan 10
 name Sales
vlan 30
 name Servers
!
interface GigabitEthernet0/1
 switchport mode trunk
 switchport trunk native vlan 1
 no shutdown
!
interface FastEthernet0/1
 switchport mode access
 switchport access vlan 10
 no shutdown
!
interface FastEthernet0/2
 switchport mode access
 switchport access vlan 30
 no shutdown
!
end
write memory
```

#### Host Settings:
* **PC1**: IP `192.168.10.50`, Mask `255.255.255.0`, Gateway `192.168.10.1` (Connected to `SW1 Fa0/1`)
* **Server1**: IP `192.168.30.10`, Mask `255.255.255.0`, Gateway `192.168.30.1` (Connected to `SW1 Fa0/2`)

#### Verified Fix Deployed by NetSage AI:
```cisco
R1# configure terminal
R1(config)# interface GigabitEthernet0/0.30
R1(config-subif)# no shutdown
R1(config-subif)# end
R1# write memory
```

---

## 2. UC-02: Native VLAN Mismatch Lab

#### Switch `SW1`:
```cisco
enable
configure terminal
hostname SW1
interface GigabitEthernet0/1
 switchport mode trunk
 switchport trunk native vlan 10
 no shutdown
```

#### Switch `SW2`:
```cisco
enable
configure terminal
hostname SW2
interface GigabitEthernet0/1
 switchport mode trunk
 switchport trunk native vlan 20
 no shutdown
```

#### Verified Fix:
```cisco
SW1(config-if)# switchport trunk native vlan 1
SW2(config-if)# switchport trunk native vlan 1
```

---

## 3. UC-03: DHCP Relay Lab (`ip helper-address`)

#### Router `R1` Fix:
```cisco
R1(config)# interface GigabitEthernet0/0.20
R1(config-subif)# ip helper-address 192.168.100.10
R1(config-subif)# end
```

---

## 4. UC-04: NAT PAT Overload Lab

#### Router `R1` Fix:
```cisco
R1(config)# no ip nat inside source list 1 interface GigabitEthernet0/0/1
R1(config)# ip nat inside source list 1 interface GigabitEthernet0/0/1 overload
R1(config)# end
R1# clear ip nat translation *
```
