/* SPDX-License-Identifier: GPL-2.0-only */
/* QEMU pc profile: numeric PM control protocol, independent of firmware text. */
#include <linux/err.h>
#include <linux/init.h>
#include <linux/reboot.h>
#include <asm/io.h>

static int glyph_poweroff(struct sys_off_data *data)
{
    outw(0x2000, 0x604);
    return NOTIFY_DONE;
}

static int __init glyph_power_setup(void)
{
    struct sys_off_handler *handler;
    handler = register_sys_off_handler(SYS_OFF_MODE_POWER_OFF,
                                      SYS_OFF_PRIO_PLATFORM, glyph_poweroff, NULL);
    return IS_ERR(handler) ? PTR_ERR(handler) : 0;
}
device_initcall(glyph_power_setup);
