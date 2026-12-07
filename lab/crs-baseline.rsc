# =====================================================================
# Workshop baseline for MikroTik CRS3xx/CRS5xx (RouterOS v7.x)
# Paste into Terminal (WinBox/WebFig) AFTER: /system reset-configuration no-defaults=yes
# Instructor: change GROUP_NO / passwords before class.
#
#   ether1  = management (protected, never touched by AI)   192.168.88.1/24
#   ether2  = trunk to upstream / other group's switch
#   ether3-ether8 = lab access ports (AI will configure these)
# =====================================================================

:local groupNo 1

/system identity set name=("crs-lab-g" . $groupNo)
/system clock set time-zone-name=Asia/Bangkok
/system ntp client set enabled=yes
/system ntp client servers add address=time.cloudflare.com

# --- bridge: all ports except ether1, VLAN filtering OFF at start -----
/interface bridge add name=bridge1 vlan-filtering=no comment="lab bridge"
:foreach i in=[/interface ethernet find where name!="ether1"] do={
  /interface bridge port add bridge=bridge1 interface=[/interface ethernet get $i name]
}

# --- management on dedicated port ------------------------------------
/interface ethernet set ether1 comment="MGMT - do not touch"
/ip address add address=192.168.88.1/24 interface=ether1 comment="mgmt"
/ip pool add name=mgmt-pool ranges=192.168.88.100-192.168.88.150
/ip dhcp-server add name=mgmt-dhcp interface=ether1 address-pool=mgmt-pool
/ip dhcp-server network add address=192.168.88.0/24 gateway=192.168.88.1

# --- services: only HTTPS (REST API), SSH, WinBox --------------------
/certificate add name=local-ca common-name=crs-lab-ca key-usage=key-cert-sign,crl-sign
/certificate sign local-ca
/certificate add name=webfig common-name=192.168.88.1 subject-alt-name=IP:192.168.88.1
/certificate sign webfig ca=local-ca
/ip service set www-ssl certificate=webfig disabled=no tls-version=only-1.2 address=192.168.88.0/24
/ip service set www disabled=yes
/ip service set telnet disabled=yes
/ip service set ftp disabled=yes
/ip service set api disabled=yes
/ip service set api-ssl disabled=yes
/ip service set ssh address=192.168.88.0/24
/ip service set winbox address=192.168.88.0/24

# --- users: admin for humans, 'cline' with limited rights for AI -----
# 'cline' cannot: change users/passwords, reboot, sniff, run scripts with policy escalation
/user group add name=ai-operator policy=read,write,rest-api,api,test,!local,!telnet,!ssh,!ftp,!reboot,!policy,!password,!sensitive,!sniff,!romon,!winbox,!web
/user add name=cline group=ai-operator password="ChangeMe-Lab-2026" comment="AI agent via REST"
/user set admin password="ChangeMe-Admin-2026"

# --- MAC access for recovery if IP config breaks ---------------------
/tool mac-server set allowed-interface-list=all
/tool mac-server mac-winbox set allowed-interface-list=all

:log info "workshop baseline applied"
