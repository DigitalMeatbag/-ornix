"""Compile-time availability under native GNU feature selection."""
DECLARED = (
    'strstr getenv atol atoll asprintf sbrk abort atof getcwd madvise stpcpy strnlen strsignal '
    'strverscmp strtol strtoul strtoll strtoull setenv unsetenv errno snprintf vsnprintf '
    'vasprintf malloc realloc calloc free getopt clock getpagesize ffs clearerr_unlocked '
    'feof_unlocked ferror_unlocked fflush_unlocked fgetc_unlocked fgets_unlocked fileno_unlocked '
    'fputc_unlocked fputs_unlocked fread_unlocked fwrite_unlocked getchar_unlocked getc_unlocked '
    'putchar_unlocked putc_unlocked getrlimit setrlimit getrusage times sigaltstack').split()
TYPES = ('long long', 'unsigned long long int', 'long long int', 'intmax_t', 'intptr_t',
         'uintmax_t', 'uintptr_t', 'struct tms', 'clock_t')
EXTRA = ('errno.h', 'signal.h', 'sys/ioctl.h')
CHECKS = {'HAVE_DECL_' + k.upper(): 'sizeof(&' + k + ') > 0' for k in DECLARED}
CHECKS.update({'HAVE_' + k.upper().replace(' ', '_'): 'sizeof(' + k + ') > 0' for k in TYPES})
CHECKS.update({'INT64_T_IS_LONG': '__builtin_types_compatible_p(int64_t, long)',
               'HAVE_LC_MESSAGES': 'sizeof(LC_MESSAGES) > 0',
               'HAVE_LANGINFO_CODESET': 'sizeof(CODESET) > 0',
               'HOST_HAS_F_SETLKW': 'sizeof(F_SETLKW) > 0',
               'GWINSZ_IN_SYS_IOCTL': 'sizeof(TIOCGWINSZ) > 0 && sizeof(struct winsize) > 0'})


def program(data, count, extra=0):
    marker = b'count != 38'
    if data.count(marker) != 1 or count != 38 + len(CHECKS) + extra:
        raise ValueError('Unexpected probe count')
    return data.replace(marker, b'count != ' + str(count).encode())
