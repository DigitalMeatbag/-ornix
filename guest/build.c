/* Minimal native dependency builder, version 1. No macro language. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>
#include "text.h"

#define LIMIT 128
struct rule {
    char *name, *deps[LIMIT], *cmd[LIMIT];
    int nd, nc, state, changed;
};
static struct rule rules[LIMIT];
static int nr;
static void fail(const char *message)
{
    fprintf(stderr, "build: %s\n", message);
    exit(1);
}
static int find(const char *name)
{
    int i;
    for (i = 0; i < nr; ++i) if (!strcmp(name, rules[i].name)) return i;
    return -1;
}
static int stamp(const char *name, struct stat *st)
{
    return !stat(name, st);
}
static int newer(struct stat *a, struct stat *b)
{
    return a->st_mtim.tv_sec > b->st_mtim.tv_sec ||
        (a->st_mtim.tv_sec == b->st_mtim.tv_sec && a->st_mtim.tv_nsec > b->st_mtim.tv_nsec);
}
static int run(int index)
{
    struct rule *r = &rules[index];
    struct stat target, dep;
    int exists, dirty, i, child, status;
    if (r->state == 1) fail("dependency cycle");
    if (r->state == 2) return r->changed;
    r->state = 1;
    exists = stamp(r->name, &target);
    dirty = !exists;
    for (i = 0; i < r->nd; ++i) {
        int n = find(r->deps[i]);
        if (n >= 0 && run(n)) dirty = 1;
        if (!stamp(r->deps[i], &dep)) {
            if (n < 0) fail("missing input");
            dirty = 1;
        } else if (exists && newer(&dep, &target)) dirty = 1;
    }
    if (dirty) for (i = 0; i < r->nc; ++i) {
        puts(r->cmd[i]);
        fflush(stdout);
        child = fork();
        if (child < 0) fail("fork failed");
        if (!child) {
            execl("/bin/sh", "sh", "-c", r->cmd[i], (char *)0);
            _exit(127);
        }
        if (waitpid(child, &status, 0) != child || !WIFEXITED(status) || WEXITSTATUS(status))
            fail("recipe failed");
    }
    r->state = 2;
    return r->changed = dirty;
}
int main(int argc, char **argv)
{
    FILE *f;
    char *line = NULL, *p, *word, *save;
    size_t capacity = 0;
    ssize_t size;
    unsigned char last = 0;
    struct rule *r = NULL;
    int target;
    if (argc == 2 && !strcmp(argv[1], "-v")) { puts("Þornix build 1"); return 0; }
    f = fopen("Buildfile", "r");
    if (!f) fail("cannot open Buildfile");
    while ((size = getline(&line, &capacity, f)) >= 0) {
        if (!glyph_text(line, size, &last)) fail("noncanonical Buildfile");
        if (size && line[size - 1] == '\n') line[--size] = 0;
        if (!size || line[0] == '#') continue;
        if (line[0] == '\t') {
            if (!r || r->nc == LIMIT) fail("invalid recipe");
            r->cmd[r->nc++] = strdup(line + 1);
            continue;
        }
        p = strchr(line, ':');
        if (!p || nr == LIMIT) fail("invalid rule");
        *p++ = 0;
        if (!*line || strpbrk(line, " \t") || find(line) >= 0) fail("invalid or duplicate target");
        r = &rules[nr++];
        r->name = strdup(line);
        for (word = strtok_r(p, " \t", &save); word; word = strtok_r(NULL, " \t", &save)) {
            if (r->nd == LIMIT) fail("too many inputs");
            r->deps[r->nd++] = strdup(word);
        }
    }
    if (ferror(f)) fail("read failed");
    fclose(f);
    free(line);
    target = argc > 1 ? find(argv[1]) : 0;
    if (!nr || target < 0 || argc > 2) fail("unknown target");
    run(target);
    return 0;
}
