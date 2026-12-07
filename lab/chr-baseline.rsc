# =====================================================================
# Workshop baseline for MikroTik CHR (RouterOS v7.15+)
# Paste the WHOLE block (including the outer { }) into the CHR terminal:
#   Windows/Docker : ssh -p 2222 admin@localhost   (or: docker attach chr-lab)
#   Mac/UTM        : UTM console window, or ssh admin@<VM-IP>
# The first login asks you to set a new admin password.
#
#   ether1        = management (DHCP client, protected - AI never touches it)
#   ether2        = "trunk" port
#   ether3-ether6 = lab access ports (AI configures these)
#
# mgmtNet = source addresses allowed to reach REST/SSH/WinBox.
# CHR sees the real client IP (Docker bridge 172.x/192.168.x, UTM host 192.168.64.1), so allow
# private ranges. CHR itself is only reachable via 127.0.0.1-bound ports (Docker) or the UTM host network.
# Tighten this when you reuse the script on a real router.
# =====================================================================
{
:local mgmtNet "10.0.0.0/8,172.16.0.0/12,192.168.0.0/16"
:local aiPass "ChangeMe-Lab-2026"

/system identity set name="chr-lab"
/system clock set time-zone-name=Asia/Bangkok

# --- management: keep CHR default DHCP client on ether1 -------------
:if ([:len [/ip dhcp-client find where interface=ether1]] = 0) do={
  /ip dhcp-client add interface=ether1
}
/interface ethernet set [find default-name=ether1] comment="MGMT - do not touch"

# --- bridge: every port except ether1, VLAN filtering OFF at start ---
/interface bridge add name=bridge1 vlan-filtering=no comment="lab bridge"
:foreach i in=[/interface ethernet find where default-name!="ether1"] do={
  /interface bridge port add bridge=bridge1 interface=[/interface ethernet get $i name]
}

# --- services: only HTTPS (REST API), SSH, WinBox --------------------
/certificate add name=local-ca common-name=chr-lab-ca key-usage=key-cert-sign,crl-sign
/certificate sign local-ca
/certificate add name=webfig common-name=chr-lab
/certificate sign webfig ca=local-ca
/ip service set www-ssl certificate=webfig disabled=no address=$mgmtNet
/ip service set www disabled=yes
/ip service set telnet disabled=yes
/ip service set ftp disabled=yes
/ip service set api disabled=yes
/ip service set api-ssl disabled=yes
/ip service set ssh address=$mgmtNet
/ip service set winbox address=$mgmtNet

# --- AI user with limited rights -------------------------------------
/user group add name=ai-operator policy=read,write,rest-api,api,test,!local,!telnet,!ssh,!ftp,!reboot,!policy,!password,!sensitive,!sniff,!romon,!winbox,!web
/user add name=cline group=ai-operator password=$aiPass comment="AI agent via REST"

:log info "workshop baseline applied"
:put "baseline OK - REST API: https://<host>/rest  user=cline"
}
