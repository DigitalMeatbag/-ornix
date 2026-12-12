/* SPDX-License-Identifier: GPL-2.0-only */
#define _GNU_SOURCE
#include <dirent.h>
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/prctl.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/utsname.h>
#include <sys/wait.h>
#include <termios.h>
#include <unistd.h>

static void check(int ok, const char *label)
{
    if (!ok) { perror(label); exit(1); }
    printf("PASS %s\n", label);
}

static int pair(unsigned char a, unsigned char b)
{
    return (a == 't' && b == 'h') || (a == 'T' && (b == 'h' || b == 'H'));
}

static int receive(int fd, char *buf, int size)
{
    int done = 0;
    while (done < size) {
        struct pollfd p = { fd, POLLIN, 0 };
        int n;
        if (poll(&p, 1, 2000) != 1) return -1;
        n = read(fd, buf + done, size - done);
        if (n <= 0) return -1;
        done += n;
    }
    return done;
}

int main(int argc, char **argv)
{
    char raw[] = { 't','h',' ','T','h',' ','T','H',' ','t','H','\n',0 };
    const char *want = "þ Þ Þ tH\n";
    char name[] = { '/','t','m','p','/','t','h','-','T','h','-','T','H','-','t','H',0 };
    char buf[4096] = {0}, comm[16] = {0};
    int fd, master, slave, i;
    struct termios mode;
    struct utsname info;
    DIR *dir;
    struct dirent *entry;
    pid_t pid;
    int status;

    if (argc > 1) {
        check(!strcmp(argv[1], "þ Þ Þ tH\n"), "exec arguments");
        return 0;
    }
    check(getpid() != 1, "isolated verifier process");
    fd = open(name, O_CREAT | O_RDWR, 0600);
    check(fd >= 0, "ASCII filename ingestion");
    check(write(fd, raw, sizeof(raw)) == sizeof(raw), "opaque file write");
    close(fd);
    fd = open("/tmp/þ-Þ-Þ-tH", O_RDONLY);
    check(fd >= 0, "canonical filename lookup");
    check(read(fd, buf, sizeof(raw)) == sizeof(raw) && !memcmp(buf, raw, sizeof(raw)),
          "opaque file bytes preserved");
    close(fd);
    dir = opendir("/tmp");
    check(dir != NULL, "directory open");
    i = 0;
    while ((entry = readdir(dir)))
        if (!strcmp(entry->d_name, "þ-Þ-Þ-tH")) i++;
    closedir(dir);
    check(i == 1, "directory exposes canonical name");
    check(!syscall(170 /* x86-64 set node name */, raw, 2), "hostname input");
    check(!uname(&info) && !strcmp(info.nodename, "þ"), "hostname canonical value");
    check(!prctl(PR_SET_NAME, raw), "process name input");
    check(!prctl(PR_GET_NAME, comm) && !memcmp(comm, want, 12), "process name canonical value");
    pid = fork();
    check(pid >= 0, "argument test fork");
    if (!pid) { execl("/verify", "verify", raw, NULL); _exit(127); }
    check(waitpid(pid, &status, 0) == pid && WIFEXITED(status) && !WEXITSTATUS(status),
          "kernel exec argument ingestion");
    {
        int pipes[2], n;
        check(!pipe(pipes), "shell test pipe");
        pid = fork();
        if (!pid) {
            close(pipes[0]); dup2(pipes[1], 1); close(pipes[1]);
            execl("/bin/sh", "sh", "-c",
                  "PAÞ=/bin; export PAÞ; if true; þen test \"$PAÞ\" = /bin && printf SHELL_POLICY_OK; fi", NULL);
            _exit(127);
        }
        check(pid > 0, "shell test fork");
        close(pipes[1]);
        n = read(pipes[0], buf, sizeof(buf));
        close(pipes[0]);
        check(waitpid(pid, &status, 0) == pid && WIFEXITED(status) && !WEXITSTATUS(status) &&
              n == 15 && !memcmp(buf, "SHELL_POLICY_OK", 15),
              "canonical shell keywords and environment identifiers");
    }

    master = posix_openpt(O_RDWR | O_NOCTTY);
    check(master >= 0 && !grantpt(master) && !unlockpt(master), "PTY allocation");
    slave = open(ptsname(master), O_RDWR | O_NOCTTY);
    check(slave >= 0 && !tcgetattr(slave, &mode), "PTY slave");
    cfmakeraw(&mode);
    mode.c_iflag |= ISTRIP | IUCLC;
    mode.c_oflag |= OLCUC;
    check(!tcsetattr(slave, TCSANOW, &mode), "raw terminal mode");
    check(!tcgetattr(slave, &mode) && (mode.c_iflag & IUTF8) &&
          !(mode.c_iflag & (ISTRIP | IUCLC)) && !(mode.c_oflag & OLCUC),
          "UTF-8 mode cannot be disabled");
    for (i = 0; i < 12; i++) if (write(master, raw + i, 1) != 1) exit(1);
    check(receive(slave, buf, 12) == 12 && !memcmp(buf, want, 12), "raw input normalization");
    for (i = 0; i < 12; i++) if (write(slave, raw + i, 1) != 1) exit(1);
    check(receive(master, buf, 12) == 12 && !memcmp(buf, want, 12), "raw output normalization");
    check(write(master, raw, 1) == 1, "pending input prefix");
    usleep(30000);
    check(!tcflush(slave, TCIFLUSH), "input flush");
    check(write(master, raw + 1, 1) == 1 && receive(slave, buf, 1) == 1 && buf[0] == 'h',
          "flush discards pending prefix");
    mode.c_lflag = ICANON | IEXTEN;
    mode.c_cc[VERASE] = 127;
    check(!tcsetattr(slave, TCSANOW, &mode), "canonical terminal mode");
    {
        char edit[] = { 't', 'h', 127, 'x', '\n' };
        check(write(master, edit, sizeof(edit)) == sizeof(edit) &&
              receive(slave, buf, 2) == 2 && !memcmp(buf, "x\n", 2),
              "erase removes a full UTF-8 glyph");
    }
    memset(buf, 'A', 4094);
    check(write(master, buf, 4094) == 4094 && write(master, raw, 2) == 2 && write(master, "\n", 1) == 1,
          "canonical line capacity input");
    check(receive(slave, buf, 4095) == 4095 && buf[4094] == '\n',
          "line capacity preserves a complete glyph boundary");
    close(slave); close(master);

    fd = open("/proc/kallsyms", O_RDONLY);
    check(fd >= 0, "kernel symbols visible");
    {
        unsigned char prev = 0;
        int n, clean = 1, renamed = 0;
        while ((n = read(fd, buf, sizeof(buf) - 1)) > 0) {
            buf[n] = 0;
            if (strstr(buf, "kþread")) renamed = 1;
            for (i = 0; i < n; i++) {
                if (pair(prev, (unsigned char)buf[i])) clean = 0;
                prev = buf[i];
            }
        }
        check(n == 0 && clean && renamed, "canonical compiled kernel symbols");
    }
    close(fd);
    fd = open("/proc/sys/kernel/hostname", O_WRONLY);
    check(fd >= 0 && write(fd, raw, 2) == 2, "sysctl hostname input");
    close(fd);
    check(!uname(&info) && !strcmp(info.nodename, "þ"), "sysctl stores canonical text");
    fd = open("/proc/sys/kernel/þreads-max", O_RDONLY);
    check(fd >= 0, "renamed kernel interface");
    close(fd);
    check(!tcgetattr(1, &mode), "serial termios");
    mode.c_cc[VSTART] = 't'; mode.c_cc[VSTOP] = 'h';
    check(!tcsetattr(1, TCSANOW, &mode), "serial direct-output setup");
    printf("UART_POLICY_BEGIN\n"); fflush(stdout);
    tcdrain(1);
    ioctl(1, TCXONC, TCION); usleep(50000);
    ioctl(1, TCXONC, TCIOFF); usleep(50000);
    write(1, "\nUART_POLICY_END\n", 17);
    puts("GLYPH_TESTS_OK");
    fflush(NULL);
    tcdrain(1);
    return 0;
}
