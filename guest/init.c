/* SPDX-License-Identifier: GPL-2.0-only */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <termios.h>
#include <unistd.h>

static void setup(const char *kind, const char *name)
{
    if (mount(kind, name, kind, 0, NULL)) {
        perror(name);
        for (;;) pause();
    }
}

int main(void)
{
    char args[4096] = {0};
    int fd, smoke = 0;
    mkdir("/dev", 0755);
    setup("devtmpfs", "/dev");
    setup("proc", "/proc");
    setup("sysfs", "/sys");
    setup("tmpfs", "/tmp");
    mkdir("/dev/pts", 0755);
    setup("devpts", "/dev/pts");
    fd = open("/proc/cmdline", O_RDONLY);
    if (fd >= 0) {
        read(fd, args, sizeof(args) - 1);
        close(fd);
        smoke = strstr(args, "glyph.smoke=1") != NULL;
    }
    setenv("TERM", "vt100", 1);
    setenv("LANG", "C.UTF-8", 1);
    setenv("PAÞ", "/bin", 1);
    setenv("HOME", "/root", 1);
    setenv("PS1", "þornix:\\w# ", 1);
    chdir("/root");
    puts("\nÞornix: mandatory kernel glyph policy");
    for (;;) {
        int status = 0;
        pid_t pid = fork();
        if (!pid) {
            struct termios mode;
            setsid();
            fd = open("/dev/ttyS0", O_RDWR);
            ioctl(fd, TIOCSCTTY, 0);
            dup2(fd, 0); dup2(fd, 1); dup2(fd, 2);
            if (fd > 2) close(fd);
            if (!tcgetattr(0, &mode)) {
                mode.c_iflag |= IUTF8;
                tcsetattr(0, TCSANOW, &mode);
            }
            if (smoke)
                execl("/verify", "verify", NULL);
            else
                execl("/bin/sh", "sh", "-i", NULL);
            perror("exec");
            _exit(127);
        }
        if (pid < 0) {
            perror("fork");
            sleep(1);
            continue;
        }
        while (waitpid(pid, &status, 0) < 0 && errno == EINTR) {}
        if (smoke) {
            puts(WIFEXITED(status) && WEXITSTATUS(status) == 0
                 ? "GLYPH_BOOT_OK" : "GLYPH_BOOT_FAIL");
            fflush(NULL);
            tcdrain(1);
            sync();
            reboot(RB_POWER_OFF);
            for (;;) pause();
        }
    }
}
