FROM alpine:3.23
RUN apk add --no-cache qemu-system-x86_64 seabios
COPY out/bzImage out/initramfs.cpio.gz /boot/
COPY engine/run.sh /usr/local/bin/boot-kernel
RUN chmod 755 /usr/local/bin/boot-kernel
USER 1000:1000
ENTRYPOINT ["/usr/local/bin/boot-kernel"]
