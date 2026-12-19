/* Private, fixed-answer GMP template substitution; no configure probes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "make-utf8.h"
#include "settings.h"
static char input[131072], output[262144];
int main(int argc, char **argv)
{
    FILE *f;
    size_t n, i=0, out=0;
    unsigned char last=0;
    unsigned int used=0;
    if (argc!=2 || !(f=fopen(argv[1],"rb"))) return 2;
    n=fread(input,1,sizeof(input),f);
    if (n==sizeof(input) || ferror(f) || fclose(f) || !glyph_text(input,n,&last)) return 2;
    while (i<n) {
        if (input[i]=='@') {
            size_t end=i+1, k;
            while (end<n && input[end]!='@') ++end;
            if (end==n) return 2;
            for (k=0;k<8;++k)
                if (strlen(keys[k])==end-i-1 && !memcmp(input+i+1,keys[k],end-i-1)) break;
            if (k==8 || out+strlen(values[k])>=sizeof(output)) return 2;
            memcpy(output+out,values[k],strlen(values[k]));out+=strlen(values[k]);used|=1U<<k;i=end+1;
        } else {
            if (out==sizeof(output)) return 2;
            output[out++]=input[i++];
        }
    }
    last=0;
    if (used!=255 || !glyph_text(output,out,&last)) return 2;
    return fwrite(output,1,out,stdout)!=out || fflush(stdout) ? 2:0;
}
