# Control kernel

Boot a separate x86-64 Linux kernel inside a Docker container using QEMU.
The guest contains only an Alpine-packaged Linux `linux-virt` kernel, a static
BusyBox binary, and our `/init`. No full guest distribution, disk, networking,
or persistent storage is configured. The kernel is prebuilt, not compiled from
source. Docker's own Linux kernel remains the container host.

Requires Docker Desktop running Linux containers and Docker Compose v2.
QEMU uses software emulation, so nested virtualization, KVM, and privileged
containers are not required.

## Build and run

From this directory:

```powershell
docker compose up --build -d
docker compose attach kernel
```

Press Enter if the shell prompt is not visible after attaching. `uname -a`
shows the guest kernel; `cat /proc/1/comm` shows its init process.
Detach without stopping with Ctrl+P, then Ctrl+Q. Run `poweroff -f` inside the
guest to shut it down. `exit` starts another shell because init must stay alive.

For a disposable foreground session instead:

```powershell
docker compose run --rm kernel
```

All guest changes are lost on shutdown. To stop and remove the service:

```powershell
docker compose down
```

## Verify a boot

```powershell
docker compose run --rm -T -e KERNEL_APPEND=control.smoke=1 kernel
```

The guest checks PID 1, `/proc`, `/sys`, `/dev`, and shell terminal setup, prints `CONTROL_BOOT_OK`,
then powers off. A successful check requires that marker and exit status 0.

## Settings

Compose accepts `MEMORY` (default `256M`), `CPUS` (default `1`), and
`KERNEL_APPEND` (additional kernel arguments) from the environment or a local
`.env` file. For example, in PowerShell:

```powershell
$env:MEMORY = '512M'
docker compose up -d --force-recreate
```

Builds use Alpine 3.23 repositories; rebuilding with
`docker compose build --pull --no-cache` picks up their current kernel and package updates. Package versions
are not locked. Shell files must retain LF line endings (see `.gitattributes`).

References: [QEMU direct Linux boot](https://www.qemu.org/docs/master/system/linuxboot.html),
[Alpine linux-virt](https://pkgs.alpinelinux.org/package/v3.23/main/x86_64/linux-virt).
