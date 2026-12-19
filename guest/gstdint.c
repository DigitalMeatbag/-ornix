/* Private gstdint recipe branch emission using inherited answers. */
#include <stdio.h>
#include <string.h>
#include "make-utf8.h"
#include "parts.h"
int main(void) {
    char line[512]; unsigned char last=0; FILE *f=fopen("version.log","r");
    if (!f || !fgets(line,sizeof(line),f) || !strchr(line,'\n') || fclose(f)) return 2;
    line[strcspn(line,"\r\n")]=0;
    if (!*line || !glyph_text(line,strlen(line),&last)) return 2;
    printf("/* generated for  %s */\n",line);
    fputs(parts[0],stdout);fputs("#include <stdint.h>\n",stdout);
    fputs(parts[1],stdout);fputs(parts[4],stdout);fputs(parts[5],stdout);fputs(parts[13],stdout);
    return fflush(stdout)?2:0;
}
