# MikroTik CHR (x86_64) inside QEMU. Fast only with KVM (Linux / Windows WSL2).
# Mac: use UTM + CHR arm64 instead (see docs/M1-chr-lab.md).
FROM debian:bookworm-slim
ARG CHR_VERSION=7.18.2
RUN apt-get update \
 && apt-get install -y --no-install-recommends qemu-system-x86 qemu-utils unzip wget ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN wget -q "https://download.mikrotik.com/routeros/${CHR_VERSION}/chr-${CHR_VERSION}.img.zip" -O /tmp/chr.zip \
 && unzip /tmp/chr.zip -d /tmp/chr && mv /tmp/chr/*.img /opt/chr.img && rm -rf /tmp/chr /tmp/chr.zip
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 22 80 443 8291
VOLUME /data
ENTRYPOINT ["/entrypoint.sh"]
