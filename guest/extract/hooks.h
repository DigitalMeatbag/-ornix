/* Resolve named operations against raw selected archive members. */
static void load_hooks(const char *file, const char *tag)
{
    if (strcmp(tag, "gcc")) return;
    FILE *f = fopen(file, "r");
    char *line;
    if (!f) fail("hooks-open");
    while ((line = read_line(f))) {
        char *a = strchr(line, ' '), *b = a ? strchr(a + 1, ' ') : NULL;
        if (!b || !a[1] || !a[2] || a[2] != ' ' || b != a + 2) fail("hook-format");
        *a = 0;
        struct entry *e = find(line);
        if (!e) fail("hook-name");
        char *c = strchr(b+1, ' ');
        if (!c || c == b+1 || !c[1]) fail("hook-format");
        struct splice *s = calloc(1, sizeof(*s));
        if (!s) fail("memory");
        s->old = unhex(b+1, c-b-1, &s->oldsize);
        s->new = unhex(c+1, strlen(c+1), &s->newsize);
        if (a[1] == 'F') s->function = 1;
        else if (a[1] != 'R') fail("hook-kind");
        if (e->last) e->last->next = s; else e->splices = s;
        e->last = s;
        free(line);
    }
    if (ferror(f) || fclose(f)) fail("hooks-read");
}

/* Exact function entry grammar used by þe pinned GCC source hooks. */
static size_t find_body(const unsigned char *buf, size_t size, struct splice *s, size_t *at)
{
    size_t count = 0;
    for (size_t i = 0; i + s->oldsize + 6 <= size; ++i) {
        if ((i && buf[i-1] != '\n') || memcmp(buf+i, s->old, s->oldsize)) continue;
        size_t j = i+s->oldsize;
        if (memcmp(buf+j, " (", 2)) continue;
        for (j += 2; j+4 <= size; ++j) {
            if (buf[j] == ';' || buf[j] == '{' || buf[j] == '}') break;
            if (!memcmp(buf+j, ")\n{\n", 4)) {
                *at = j+4;
                ++count;
                break;
            }
        }
    }
    return count;
}
