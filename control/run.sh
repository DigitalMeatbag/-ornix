#!/bin/sh
set -eu

exec qemu-system-x86_64 \
    -machine pc \
    -accel tcg,thread=multi \
    -cpu max \
    -m "${MEMORY:-256M}" \
    -smp "${CPUS:-1}" \
    -kernel /boot/bzImage \
    -initrd /boot/initramfs.cpio.gz \
    -append "console=ttyS0,115200 rdinit=/init panic=-1 ${KERNEL_APPEND:-}" \
    -nographic \
    -monitor none \
    -nic none \
    -no-reboot \
    "$@"
