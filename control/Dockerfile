FROM alpine:3.23 AS boot

RUN apk add --no-cache linux-virt busybox-static cpio gzip

WORKDIR /rootfs
RUN mkdir -p bin dev proc sys tmp root etc \
    && cp /bin/busybox.static bin/busybox \
    && chroot /rootfs /bin/busybox --install -s /bin
COPY init /rootfs/init
RUN chmod 755 init \
    && mkdir /boot-assets \
    && cp /boot/vmlinuz-virt /boot-assets/bzImage \
    && find . -print0 | cpio --null -o --format=newc | gzip -9 > /boot-assets/initramfs.cpio.gz

FROM alpine:3.23
RUN apk add --no-cache qemu-system-x86_64 seabios
COPY --from=boot /boot-assets/ /boot/
COPY run.sh /usr/local/bin/boot-kernel
RUN chmod 755 /usr/local/bin/boot-kernel
USER 1000:1000
ENTRYPOINT ["/usr/local/bin/boot-kernel"]
