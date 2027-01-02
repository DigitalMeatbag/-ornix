/* Select only private tools. Never fall back to a system M4. */
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char **argv)
{
    if (argc != 6 || (strcmp(argv[2], "./flex") && strcmp(argv[2], "./stage1flex"))
        || (strcmp(argv[1], "./m4") && strcmp(argv[1], "./absent"))
        || setenv("M4", argv[1], 1) || setenv("LC_ALL", "C", 1)) return 125;
    execv(argv[2], argv+2);
    return 126;
}
