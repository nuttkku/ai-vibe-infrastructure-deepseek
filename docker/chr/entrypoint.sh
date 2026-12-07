#!/bin/bash
# Boot CHR in QEMU.
#   ether1 = management: QEMU user-mode NAT (10.0.2.0/24), ports forwarded from this container
#   ether2..ether6 = lab ports (isolated, link up) for bridge / VLAN exercises
# Console: `docker attach chr-lab`  (detach: Ctrl-P Ctrl-Q)  <- recovery path if REST/SSH breaks
set -e
DISK=/data/chr.img
if [ ! -f "$DISK" ]; then
  cp /opt/chr.img "$DISK"
  echo ">>> fresh CHR disk created"
fi

ACCEL=(-machine accel=tcg)
if [ -c /dev/kvm ] && [ -w /dev/kvm ]; then
  ACCEL=(-enable-kvm -cpu host)
  echo ">>> KVM acceleration enabled"
else
  echo ">>> WARNING: /dev/kvm not available - software emulation (slow)"
fi

NICS=(-netdev "user,id=mgmt,net=10.0.2.0/24,hostfwd=tcp::22-:22,hostfwd=tcp::80-:80,hostfwd=tcp::443-:443,hostfwd=tcp::8291-:8291"
      -device virtio-net-pci,netdev=mgmt)
for i in 2 3 4 5 6; do
  NICS+=(-netdev "user,id=lan$i,restrict=on" -device "virtio-net-pci,netdev=lan$i")
done

exec qemu-system-x86_64 "${ACCEL[@]}" -m "${CHR_RAM_MB:-512}" -smp 1 -nographic -serial mon:stdio \
  -drive "file=$DISK,format=raw,if=virtio" "${NICS[@]}"
