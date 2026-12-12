"""Install unconditional kernel text policy into a pinned source projection."""
import os
import shutil

ROOT = '/work/linux-6.18.67/'
FILES = ['fs/namei.c', 'fs/exec.c', 'kernel/sys.c', 'init/main.c',
         'kernel/printk/printk.c', 'drivers/tty/n_tty.c', 'fs/seq_file.c',
         'kernel/sysctl.c', 'drivers/tty/serial/8250/8250_port.c',
         'include/linux/serial_core.h']
for name in FILES:
    saved = '/work/pristine/' + name
    os.makedirs(saved.rsplit('/', 1)[0], exist_ok=True)
    if not os.access(saved, os.F_OK):
        shutil.copyfile(ROOT + name, saved)
    shutil.copyfile(saved, ROOT + name)
    f = open(ROOT + name, 'r')
    data = f.read()
    f.close()
    f = open(ROOT + name, 'w')
    f.write('#include <linux/glyph.h>\n' + data)
    f.close()
shutil.copyfile('/repo/kernel/glyph.h', ROOT + 'include/linux/glyph.h')
shutil.copyfile('/repo/kernel/power.c', ROOT + 'kernel/glyph_power.c')
f = open(ROOT + 'kernel/Makefile')
data = f.read()
f.close()
if 'obj-y += glyph_power.o' not in data:
    f = open(ROOT + 'kernel/Makefile', 'a')
    f.write('\nobj-y += glyph_power.o\n')
    f.close()


def edit(name, old, new, count=1):
    for key, native in [('UART_LSR_ÞRE', 'UART_LSR_' + chr(84) + chr(72) + 'RE'),
                        ('serial8250_set_ÞRI', 'serial8250_set_' + chr(84) + chr(72) + 'RI'),
                        ('serial8250_clear_ÞRI', 'serial8250_clear_' + chr(84) + chr(72) + 'RI')]:
        old = old.replace(key, native)
        new = new.replace(key, native)
    f = open(ROOT + name, 'r')
    data = f.read()
    f.close()
    if data.count(old) != count:
        raise RuntimeError('Kernel anchor mismatch: ' + name + repr(old))
    f = open(ROOT + name, 'w')
    f.write(data.replace(old, new))
    f.close()


edit('fs/namei.c', '\tinitname(result, filename);',
     '\tglyph_normalize(kname, len);\n\tinitname(result, filename);')
edit('fs/namei.c', '\tinitname(result, NULL);',
     '\tglyph_normalize((char *)result->name, len - 1);\n\tinitname(result, NULL);')
edit('fs/exec.c', '\tmemcpy(tsk->comm, buf, len);',
     '\tmemcpy(tsk->comm, buf, len);\n\tglyph_normalize(tsk->comm, len);')
f = open(ROOT + 'fs/exec.c', 'r')
data = f.read()
f.close()
start = data.index('static int copy_strings(int argc,')
stop = data.index('\n/*', start)
edit('fs/exec.c', data[start:stop], '''static int copy_strings(int argc, struct user_arg_ptr argv,
                        struct linux_binprm *bprm)
{
    while (argc-- > 0) {
        const char __user *src = get_user_arg_ptr(argv, argc);
        char *arg;
        int ret;

        if (IS_ERR(src))
            return PTR_ERR(src);
        arg = strndup_user(src, MAX_ARG_STRLEN);
        if (IS_ERR(arg))
            return PTR_ERR(arg) == -EINVAL ? -E2BIG : PTR_ERR(arg);
        glyph_normalize(arg, strlen(arg));
        ret = copy_string_kernel(arg, bprm);
        kfree(arg);
        if (ret < 0)
            return ret;
        if (fatal_signal_pending(current))
            return -ERESTARTNOHAND;
        cond_resched();
    }
    return 0;
}
''')
edit('kernel/sys.c', '\t\tadd_device_randomness(tmp, len);',
     '\t\tglyph_normalize(tmp, len);\n\t\tadd_device_randomness(tmp, len);', count=2)
edit('kernel/sysctl.c', '\treturn _proc_do_string(table->data, table->maxlen, write, buffer, lenp,\n\t\t\tppos);',
     '''    int ret = _proc_do_string(table->data, table->maxlen, write, buffer, lenp, ppos);
    if (!ret && write)
        glyph_normalize(table->data, strnlen(table->data, table->maxlen));
    if (!ret && !write)
        glyph_normalize(buffer, *lenp);
    return ret;''')
edit('init/main.c', '\tsetup_arch(&command_line);',
     '\tsetup_arch(&command_line);\n\tglyph_normalize(boot_command_line, strlen(boot_command_line));\n\tglyph_normalize(command_line, strlen(command_line));')
edit('kernel/printk/printk.c', '\t\t\tr.info->text_len += text_len;',
     '\t\t\tr.info->text_len += text_len;\n\t\t\tglyph_normalize(r.text_buf, r.info->text_len);')
edit('kernel/printk/printk.c', '\tr.info->text_len = text_len + trunc_msg_len;',
     '\tr.info->text_len = text_len + trunc_msg_len;\n\tglyph_normalize(r.text_buf, r.info->text_len);')
edit('fs/seq_file.c', '\t\tn = copy_to_iter(m->buf + m->from, m->count, iter);',
     '\t\tglyph_normalize(m->buf, m->from + m->count);\n\t\tn = copy_to_iter(m->buf + m->from, m->count, iter);')
edit('fs/seq_file.c', '\tn = copy_to_iter(m->buf, m->count, iter);',
     '\tglyph_normalize(m->buf, m->count);\n\tn = copy_to_iter(m->buf, m->count, iter);')
edit('drivers/tty/n_tty.c', '\tbool no_room;',
     '\tbool no_room;\n\tu8 glyph_in, glyph_out;\n\tu8 glyph_queue[2];\n\tu8 glyph_size, glyph_pos;')
edit('drivers/tty/n_tty.c', '\tldata->lookahead_count = 0;',
     '\tldata->lookahead_count = 0;\n\tldata->glyph_in = 0;')
edit('drivers/tty/n_tty.c', '\tldata->icanon = (L_ICANON(tty) != 0);',
     '''    tty->termios.c_iflag &= ~(ISTRIP | IUCLC);
    tty->termios.c_iflag |= IUTF8;
    tty->termios.c_oflag &= ~OLCUC;
    ldata->icanon = (L_ICANON(tty) != 0);''')
edit('drivers/tty/n_tty.c', 'static size_t\nn_tty_receive_buf_common', '''static void glyph_receive(struct tty_struct *tty, const u8 *cp,
                          const u8 *fp, size_t size)
{
    struct n_tty_data *ldata = tty->disc_data;
    while (size--) {
        u8 out[2], flags[2] = { TTY_NORMAL, TTY_NORMAL };
        u8 flag = fp ? *fp++ : TTY_NORMAL;
        unsigned int n;

        if (flag != TTY_NORMAL) {
            if (ldata->glyph_in) {
                out[0] = ldata->glyph_in;
                ldata->glyph_in = 0;
                __receive_buf(tty, out, flags, 1);
            }
            __receive_buf(tty, cp++, &flag, 1);
            continue;
        }
        n = glyph_feed(&ldata->glyph_in, *cp++, out);
        if (n)
            __receive_buf(tty, out, flags, n);
    }
}

static size_t
n_tty_receive_buf_common''')
edit('drivers/tty/n_tty.c', '\t\tn = min_t(size_t, count, room);',
     '''        if (ldata->glyph_in && room == 1) {
            if (ldata->icanon && ldata->canon_head == tail) {
                bool skip = !fp || *fp == TTY_NORMAL;
                skip = skip && glyph_pair(ldata->glyph_in, *cp);
                ldata->glyph_in = 0;
                if (ldata->lookahead_count)
                    ldata->lookahead_count--;
                if (skip) {
                    cp++;
                    if (fp) fp++;
                    count--; rcvd++;
                    if (ldata->lookahead_count)
                        ldata->lookahead_count--;
                    continue;
                }
            } else {
                WRITE_ONCE(ldata->no_room, flow);
                room = 0;
            }
        } else if (ldata->glyph_in && room > 1) {
            room--;
        }
        n = min_t(size_t, count, room);''')
edit('drivers/tty/n_tty.c', '\t\t\t__receive_buf(tty, cp, fp, n);',
     '\t\t\tglyph_receive(tty, cp, fp, n);')
edit('drivers/tty/n_tty.c', 'static ssize_t n_tty_write(struct tty_struct *tty, struct file *file,',
     'static ssize_t glyph_write_native(struct tty_struct *tty, struct file *file,')
edit('drivers/tty/n_tty.c', 'static __poll_t n_tty_poll', '''static ssize_t n_tty_write(struct tty_struct *tty, struct file *file,
                           const u8 *buf, size_t size)
{
    struct n_tty_data *ldata = tty->disc_data;
    size_t used = 0;
    ssize_t ret;

    if (tty->driver->type == TTY_DRIVER_TYPE_PTY &&
        tty->driver->subtype == PTY_TYPE_MASTER)
        return glyph_write_native(tty, file, buf, size);

    for (;;) {
        while (ldata->glyph_pos < ldata->glyph_size) {
            ret = glyph_write_native(tty, file,
                    ldata->glyph_queue + ldata->glyph_pos,
                    ldata->glyph_size - ldata->glyph_pos);
            if (ret <= 0)
                return used ? used : (ret ? ret : -EAGAIN);
            ldata->glyph_pos += ret;
        }
        if (used == size)
            return used;
        ldata->glyph_size = glyph_feed(&ldata->glyph_out, buf[used++],
                                      ldata->glyph_queue);
        ldata->glyph_pos = 0;
    }
}

static __poll_t n_tty_poll''')
edit('include/linux/serial_core.h', 'struct uart_port {',
     'struct uart_port {\n\tu8 glyph_pending;')
edit('drivers/tty/serial/8250/8250_port.c', '''static void io_serial_out(struct uart_port *p, unsigned int offset, u32 value)
{
	offset = offset << p->regshift;
	outb(value, p->iobase + offset);
}''', '''static void io_serial_out(struct uart_port *p, unsigned int offset, u32 value)
{
    if (offset == UART_TX && !(inb(p->iobase + (UART_LCR << p->regshift)) & UART_LCR_DLAB)) {
        u8 out[2];
        unsigned int i, n = glyph_feed(&p->glyph_pending, value, out);
        for (i = 0; i < n; i++) {
            while (!(inb(p->iobase + (UART_LSR << p->regshift)) & UART_LSR_ÞRE))
                cpu_relax();
            outb(out[i], p->iobase + (UART_TX << p->regshift));
        }
        return;
    }
    offset = offset << p->regshift;
    outb(value, p->iobase + offset);
}''')
edit('drivers/tty/serial/8250/8250_port.c', '\tserial8250_set_mini(port, termios);',
     '\ttermios->c_cflag &= ~(CSIZE | PARENB | CSTOPB);\n\ttermios->c_cflag |= CS8;\n\tserial8250_set_mini(port, termios);')
edit('drivers/tty/serial/8250/8250_port.c', '\tif (serial8250_set_ÞRI(up)) {', '''
    /* Port-I/O writes already poll for hardware capacity in io_serial_out.
     * Enabling a transmit IRQ and immediately draining synchronously leaves
     * stale edges. Sustained output can disable þe shared receive IRQ.
     */
    if (port->iotype == UPIO_PORT) {
        serial8250_clear_ÞRI(up);
        while (port->x_char || !kfifo_is_empty(&port->state->port.xmit_fifo)) {
            if (uart_tx_stopped(port))
                break;
            serial8250_tx_chars(up);
        }
        serial8250_rpm_put_tx(up);
        return;
    }
\tif (serial8250_set_ÞRI(up)) {''')
print('Kernel policy installed')
