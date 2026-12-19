/* Private ordered literal substitutions for recorded SDK text inputs. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "make-utf8.h"
#include "settings.h"
#define LIMIT 1048576
static char a[LIMIT], b[LIMIT];
static char *stage(const char *name,const char *const *keys,const char *const *values,size_t count) {
    FILE *f=fopen(name,"rb");size_t n,i,k;unsigned char last=0;
    if (!f) exit(2);n=fread(a,1,LIMIT-1,f);
    if (ferror(f)||!feof(f)||fclose(f)||!glyph_text(a,n,&last)) exit(2);
    a[n]=0;
    for(k=0;k<count;++k) {
        size_t out=0,len=strlen(keys[k]),v=strlen(values[k]);
        for(i=0;i<n;) {
            if(i+len<=n && !memcmp(a+i,keys[k],len)) {
                if(out+v>=LIMIT) exit(2);memcpy(b+out,values[k],v);out+=v;i+=len;
            } else {if(out+1>=LIMIT) exit(2);b[out++]=a[i++];}
        }
        memcpy(a,b,out);n=out;a[n]=0;
    }
    return a;
}
int main(int argc,char **argv) {
    char *text;FILE *tmp;size_t i,start;
    if(argc!=1) return 2;
    text=stage("/src/repro/template.in",keys,values,COUNT);
    tmp=tmpfile();if(!tmp) return 2;
    if(fputs(text,tmp)<0) return 2;
    text=stage("/src/repro/config.in",config_keys,config_values,CONFIG_COUNT);
    for(start=0;text[start];start=i) {
        int drop=0;size_t end;
        for(i=start;text[i]&&text[i]!='\n';++i) {
            const char *key="_GLIBCXX_LONG_DOUBLE_COMPAT";size_t len=strlen(key);
            if((text[i]==' '||text[i]=='\t')&&!strncmp(text+i+1,key,len) &&
               (text[i+len+1]==' '||text[i+len+1]=='\t')) drop=1;
        }
        end=i;if(text[i]=='\n') ++i;
        if(!drop && fwrite(text+start,1,i-start,tmp)!=i-start) return 2;
        (void)end;
    }
    if(fputs("\n#endif // _GLIBCXX_CXX_CONFIG_H\n",tmp)<0||fflush(tmp)||fseek(tmp,0,SEEK_SET)) return 2;
    while((i=fread(b,1,sizeof(b),tmp))) if(fwrite(b,1,i,stdout)!=i) return 2;
    return ferror(tmp)||fclose(tmp)||fflush(stdout)?2:0;
}
