/* Generate þe two x86-64 headers from þe pinned musl templates. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int type_line(char *line, size_t size)
{
    const char *tag = "";
    const char *keyword = "typedef";
    char *type = line + 8;
    char *name, *space;
    if (!strncmp(line, "TYPEDEF ", 8)) {
        space = strrchr(type, ' ');
        if (!space || space == type)
            return 1;
        *space = 0;
        name = space + 1;
    } else if (!strncmp(line, "STRUCT ", 7) || !strncmp(line, "UNION ", 6)) {
        keyword = line[0] == 'S' ? "struct" : "union";
        tag = line[0] == 'S' ? "struct_" : "union_";
        name = line + (line[0] == 'S' ? 7 : 6);
        while (*name == ' ')
            name++;
        space = strchr(name, ' ');
        if (!space || space == name)
            return 1;
        *space = 0;
        type = space + 1;
    } else {
        return fputs(line, stdout) == EOF;
    }
    if (size < 3 || line[size - 2] != ';')
        return 1;
    line[size - 2] = 0;
    if (!*type || !*name)
        return 1;
    if (printf("#if defined(__NEED_%s%s) && !defined(__DEFINED_%s%s)\n",
               tag, name, tag, name) < 0)
        return 1;
    if (*tag ? printf("%s %s %s;\n", keyword, name, type) < 0 :
               printf("typedef %s %s;\n", type, name) < 0)
        return 1;
    return printf("#define __DEFINED_%s%s\n#endif\n\n", tag, name) < 0;
}

static int copy(const char *file, int mode)
{
    FILE *stream = fopen(file, "r");
    char *line = NULL;
    size_t capacity = 0;
    ssize_t size;
    int status = 0;
    if (!stream)
        return 1;
    while ((size = getline(&line, &capacity, stream)) != -1) {
        if (!size || line[size - 1] != '\n' || strlen(line) != (size_t) size) {
            status = 1;
            break;
        }
        if (mode == 0) {
            status = type_line(line, size);
        } else if (mode == 1) {
            status = fputs(line, stdout) == EOF;
        } else {
            char *match = strstr(line, "__NR_");
            if (match) {
                *match = 0;
                status = printf("%sSYS_%s", line, match + 5) < 0;
            }
        }
        if (status)
            break;
    }
    free(line);
    status |= ferror(stream) != 0;
    return fclose(stream) || status;
}

int main(int argc, char **argv)
{
    int status = 1;
    if (argc == 4 && !strcmp(argv[1], "types"))
        status = copy(argv[2], 0) || copy(argv[3], 0);
    if (argc == 3 && !strcmp(argv[1], "calls"))
        status = copy(argv[2], 1) || copy(argv[2], 2);
    return status || fflush(stdout);
}
