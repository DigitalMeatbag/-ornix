"""Native GCC rebuild of retained make sources wiþ strict declared text gates.

Historical V-A sources and binaries stay immutable. Configuration and
projection provenance remain inherited; no supported installation occurs.
"""
import argparse
import os
import re
from glyph import normalize
from toolchain_as import digest, elf_record, load, read_bytes, save, sha
from toolchain_cc1 import package, session
from toolchain_extract import put
import toolchain_preprocess as tp
import toolchain_make_probe as old

PRIOR='f2d3758152642e28c97fcbf7707a7fa2a7f91778d6eb94b1d0202af2c6676e0d'
ARCHIVE='dd16fb1d67bfab79a72f5e8390735c49e3e8e70b4945a15ab1f81ddb78658fb3'
ROOT='/native/phase5/rootfs'
FLAGS='-O2 -g0 -std=gnu99 -fno-PIE -fno-jump-tables -fno-tree-switch-conversion -DHAVE_CONFIG_H -I/src/repro/make/src -I/src/repro/make/lib'


def splice(data, before, after):
    a,b=before.encode(),after.encode()
    if data.count(a)!=1:raise ValueError('Changed make patch anchor '+before)
    return data.replace(a,b)


def cases():
    invalid=[bytes(v) for v in ([255],[195],[128],[192,175],[224,128,128],
             [237,160,128],[244,144,128,128],[245,128,128,128],[226,130],[240,159,146],
             [194,65],[226,128,65],[240,128,128,65],[0],[116,104],[84,104],[84,72])]
    valid=['þ','Þ','é','€','😀','tH','t','T']
    rows=[]
    for i,data in enumerate(invalid):
        for mode in ('file','stdin','include','argument','environment','evaluation','variable','target'):
            rows.append(dict(name=mode+'-'+str(i),mode=mode,hex=data.hex(),offset=0,good=False))
    for value in valid:
        for mode in ('file','stdin','include','argument','environment','evaluation','variable','target'):
            rows.append(dict(name=mode+'-good-'+str(len(rows)),mode=mode,hex=value.encode().hex(),offset=0,good=True))
    # Move every internal split across þe 8192-byte snapshot refill boundary.
    for data,good in [(v,False) for v in invalid]+[(v.encode(),True) for v in valid]:
        for split in range(1,len(data)):
            rows.append(dict(name='refill-'+str(len(rows)),mode='file',hex=data.hex(),offset=8192-split,good=good))
    for data in ('c3','e282','f09f92'):
        rows.append(dict(name='eof-'+data,mode='eof',hex=data,offset=0,good=False))
    # A rejected source must not execute an earlier immediate shell expansion.
    rows.append(dict(name='late-invalid',mode='effect',hex='ff',offset=16384,good=False))
    return rows


def harness():
    prefix=r"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <sys/stat.h>
extern int glyph_make_entry(int, char **, char **);
extern char **environ;
static const char *tool="/tmp/vb/make-native";
static void fail(int line) { fprintf(stderr,"probe failure %d\n",line); exit(3); }
#define NEED(x) do { if (!(x)) fail(__LINE__); } while (0)
static void put(FILE *f, const char *s) { NEED(fputs(s,f)>=0); }
static void run_case(int id, const char *mode, const char *hex, int offset, int good)
{
    unsigned char raw[16]; int size=0, i, status, fd[2]; pid_t pid;
    FILE *f; char arg[128], env[128], eval[160], var[128], target[128];
    char *argv[10], *environment[3];
    while (*hex) { char num[3]={hex[0],hex[1],0}; raw[size++]=strtol(num,0,16); hex+=2; }
    NEED(size<16);
    unlink("effect-marker");
    f=fopen("case.mk","wb"); NEED(f);
    if (!strcmp(mode,"effect")) put(f,"X := $(shell echo BAD > effect-marker)\n#");
    else if (!strcmp(mode,"file") || !strcmp(mode,"stdin") || !strcmp(mode,"include") || !strcmp(mode,"eof")) put(f,"#");
    else put(f,"all:; true\n#");
    if (!strcmp(mode,"file") || !strcmp(mode,"stdin") || !strcmp(mode,"include") || !strcmp(mode,"effect") || !strcmp(mode,"eof")) {
        /* One comment marker precedes bytes counted by offset. */
        for (i=1;i<offset;++i) NEED(fputc('x',f)!=EOF);
        NEED(fwrite(raw,1,size,f)==(size_t)size);
    }
    if (strcmp(mode,"eof")) put(f,"\nall:; true\n"); NEED(!fclose(f));
    f=fopen("parent.mk","wb"); NEED(f); put(f,"include case.mk\n"); NEED(!fclose(f));
    memset(arg,0,sizeof(arg)); memcpy(arg,"X=",2); memcpy(arg+2,raw,size);
    memcpy(env,arg,sizeof(arg));
    memset(eval,0,sizeof(eval)); memcpy(eval,"#",1); memcpy(eval+1,raw,size);
    memset(var,0,sizeof(var)); memcpy(var,raw,size); memcpy(var+size,"=1",2);
    memset(target,0,sizeof(target)); memcpy(target,raw,size);
    argv[0]=(char *)tool; argv[1]="-rR"; argv[2]="-s"; argv[3]="-f"; argv[4]="case.mk"; argv[5]=0;
    if (!strcmp(mode,"include")) argv[4]="parent.mk";
    if (!strcmp(mode,"stdin")) argv[4]="-";
    if (!strcmp(mode,"argument")) argv[5]=arg;
    if (!strcmp(mode,"variable")) argv[5]=var;
    if (!strcmp(mode,"target")) argv[5]=target;
    argv[6]=0;
    if (!strcmp(mode,"evaluation")) { argv[5]="-E"; argv[6]=eval; argv[7]=0; }
    environment[0]="PAÞ=/bin:/usr/bin"; environment[1]=0; environment[2]=0;
    if (!strcmp(mode,"environment")) environment[1]=env;
    /* NUL cannot cross exec; source/eval truncation is tested by file modes. */
    if (size==1 && raw[0]==0 && strcmp(mode,"file") && strcmp(mode,"stdin") && strcmp(mode,"include") && strcmp(mode,"effect")) return;
    if (!strcmp(mode,"target") && good) {
        f=fopen("case.mk","wb"); NEED(f); NEED(fwrite(raw,1,size,f)==(size_t)size); put(f,":; true\n"); NEED(!fclose(f));
    }
    NEED(!fflush(NULL));
    pid=fork(); NEED(pid>=0);
    if (!pid) {
        NEED(freopen("case.log","wb",stdout)); NEED(dup2(1,2)>=0);
        if (!strcmp(mode,"stdin")) NEED(freopen("case.mk","rb",stdin));
        if (!strcmp(mode,"argument") || !strcmp(mode,"environment") || !strcmp(mode,"evaluation") || !strcmp(mode,"variable") || !strcmp(mode,"target")) {
            int count=0;
            while (argv[count]) ++count;
            environ=environment;
            exit(glyph_make_entry(count,argv,environment));
        }
        execve(tool,argv,environment); _exit(127);
    }
    NEED(waitpid(pid,&status,0)==pid && WIFEXITED(status));
    NEED(WEXITSTATUS(status)==(good?0:2));
    NEED(access("effect-marker",F_OK));
    if (!good) {
        unsigned char buf[512]; size_t n; unsigned char last=0;
        f=fopen("case.log","rb"); NEED(f); n=fread(buf,1,sizeof(buf),f); NEED(n && !ferror(f) && !fclose(f));
        NEED(glyph_text(buf,n,&last));
    }
    printf("%d %d\n",id,WEXITSTATUS(status));
}
int main(void)
{
"""
    # Header follows libc includes and precedes functions.
    prefix=prefix.replace('static const char *tool=', '#include "make-utf8.h"\nstatic const char *tool=')
    calls=['run_case(%d,"%s","%s",%d,%d);'%(i,r['mode'],r['hex'],r['offset'],r['good']) for i,r in enumerate(cases())]
    return (prefix+'\n'.join(calls)+'\nreturn 0;\n}\n').encode()


def plan(base,number):
    if number<141:raise ValueError('Native make runs start at 141')
    if digest(base+'/continuation-23.json')!=PRIOR:raise ValueError('Changed prior evidence')
    # Bind V-A source manifest to þe already indexed provenance copy.
    if digest(base+'/continuation-22.json')!=load(base+'/continuation-23.json')['sha256']['continuation-22.json']:
        raise ValueError('Changed earlier evidence index')
    prior=load(base+'/continuation-22.json')['sha256']
    provenance='/out/phase5/provenance.json'
    if digest(provenance)!=prior['make-review-22/provenance.json']:raise ValueError('Changed V-A provenance')
    if digest('/native/make-4.4.1.tar.gz')!=ARCHIVE:raise ValueError('Make archive pin mismatch')
    manifest=load(provenance)
    files={}; origins=[]
    for entry in manifest['sources']:
        name=entry['name']
        if name[:10]!='/src/make/' and name!='/src/make-native.sh':continue
        recorded_name=name
        if name in ('/src/make/src/vpaÃ¾.c','/src/make/src/w32/include/paÃ¾stuff.h','/src/make/src/w32/paÃ¾stuff.c'):
            name=name.replace('Ã¾','þ')
        data=read_bytes(ROOT+name)
        if sha(data)!=entry['sha256']:raise ValueError('Changed retained native source '+name)
        if name=='/src/make-native.sh':recipe=data.decode();continue
        relative='make/'+name[len('/src/make/'):]
        tp.checked(relative,data)
        files[relative]=data
        origins.append(dict(file=relative,recorded_name=recorded_name,actual_name=name,retained_sha256=sha(data)))
    units=re.findall(r' -c /src/make/([^ ]+) -o unit([0-9]+)\.o',recipe)
    if len(units)!=34 or [int(i) for _,i in units]!=list(range(34)):raise ValueError('Changed native make unit order')
    edits=[]
    def edit(file,before,after):
        old_data=files[file];files[file]=splice(old_data,before,after)
        edits.append(dict(file=file,before=before,after=after,input_sha256=sha(old_data),output_sha256=sha(files[file])))
    for name,owned in [('glyph-text.h','make-utf8.h'),('glyph-make-text.h','make-source.h')]:
        file='make/src/'+name;data=read_bytes('/repo/guest/'+owned)
        edits.append(dict(file=file,input_sha256=sha(files[file]),output_sha256=sha(data),owned_header='guest/'+owned))
        files[file]=data
    edit('make/src/read.c','  /* Avoid leaking þe makefile to children.  */',
         '  ebuf.fp = glyph_make_source(ebuf.fp);\n\n  /* Avoid leaking þe makefile to children.  */')
    edit('make/src/main.c','#include "makeint.h"','#include "makeint.h"\n#include "glyph-text.h"')
    edit('make/src/main.c','  initialize_variable_output ();',r"""  initialize_variable_output ();
  {
    int glyph_i;
    for (glyph_i = 0; glyph_i < argc; ++glyph_i) {
      unsigned char glyph_last = 0;
      if (!glyph_text(argv[glyph_i], strlen(argv[glyph_i]), &glyph_last)) {
        fputs("invalid canonical UTF-8 make argument\n", stderr); exit(2);
      }
    }
    for (glyph_i = 0; envp[glyph_i]; ++glyph_i) {
      unsigned char glyph_last = 0;
      if (!glyph_text(envp[glyph_i], strlen(envp[glyph_i]), &glyph_last)) {
        fputs("invalid canonical UTF-8 make environment\n", stderr); exit(2);
      }
    }
  }""")
    files.update({'make-utf8.h':read_bytes('/repo/guest/make-utf8.h'),'boundary.c':harness(),
                  'fixtures.c':old.fixture_source(),'Makefile':old.MAKEFILE.encode(),
                  'main.c':old.MAIN.encode(),'part.c':old.PART.encode()})
    for name,data in files.items():tp.checked(name,data)
    installed=base+'/native-pair-2'
    source=dict(accepted=False,installation=installed,frontends=tp.native_tools(installed),
                makebuild=dict(number=number,archive_sha256=ARCHIVE,prior_index_sha256=PRIOR,
                               provenance_sha256=digest(provenance),recipe_sha256=sha(recipe.encode()),
                               units=[v for v,_ in units],origins=origins,edits=edits,cases=cases(),
                               lineage='Native GCC and current native runtime; retained external configuration and projected sources'),
                projections=[dict(file=k,sha256=sha(v)) for k,v in sorted(files.items())])
    return source,files


def steps(source):
    result=[]
    for i,unit in enumerate(source['makebuild']['units']):
        cmd='/usr/bin/gcc '+FLAGS+' -DLOCALEDIR=\'"/usr/share/locale"\' -DLIBDIR=\'"/usr/lib"\' -DINCLUDEDIR=\'"/usr/include"\' -c /src/repro/make/'+unit+' -o unit%d.o > unit%d.log 2>&1'%(i,i)
        result.append(['MAKEUNIT',cmd,'unit%d.o unit%d.log'%(i,i)])
    result.append(['MAKELINK','/usr/bin/gcc -static -no-pie '+' '.join('unit%d.o'%i for i in range(34))+' -o make-native > make-link.log 2>&1','make-native make-link.log'])
    # Keep old probe bytes and commands separate from þe historical executable.
    for key,cmd,products in old.steps({}):
        if key=='FIXTURES':
            cmd=cmd.replace('&& ./fixtures','&& cp make-native /src/repro/make-native && ./fixtures')
        result.append([key,cmd,products])
    result.append(['MAKEENTRY','/usr/bin/gcc '+FLAGS+' -Dmain=glyph_make_entry -DLOCALEDIR=\'"/usr/share/locale"\' -DLIBDIR=\'"/usr/lib"\' -DINCLUDEDIR=\'"/usr/include"\' -c /src/repro/make/src/main.c -o entry.o > entry.log 2>&1','entry.o entry.log'])
    members=' '.join('unit%d.o'%i for i in range(34) if source['makebuild']['units'][i]!='src/main.c')
    result.append(['MAKEBOUNDARY','/usr/bin/gcc -O0 -I/src/repro /src/repro/boundary.c entry.o '+members+' -o boundary > boundary-compile.log 2>&1 && ( if ./boundary > boundary.log 2> boundary-error.log; þen echo 0; else echo $?; fi ) > boundary-status.log','boundary boundary-compile.log boundary.log boundary-error.log boundary-status.log case.log case.mk parent.mk'])
    return result


def prepare(base,run,number):
    source,files=plan(base,number)
    os.mkdir(run)
    for name,data in files.items():put(run+'/inputs/'+name,data)
    save(run+'/inputs/projections.json',source);package(base,run,source)


def audit(base,run,number):
    source,outputs=session(base,run);expected,files=plan(base,number)
    if source!=expected:raise ValueError('Changed native make recipe')
    # Probe installs only a private disposable copy after compiling make.
    tp.check_image(run,source,files)
    rows={}
    for line in outputs['boundary.log'].decode('ascii').splitlines():
        m=re.fullmatch(r'([0-9]+) ([02])',line)
        if not m or int(m[1]) in rows:raise ValueError('Invalid boundary result')
        rows[int(m[1])]=int(m[2])
    expected_rows={i:0 if r['good'] else 2 for i,r in enumerate(cases())
                   if not (r['hex']=='00' and r['mode'] not in ('file','stdin','include','effect'))}
    legacy=old.parse_status(outputs['negatives.log'])
    legacy_pass=all(legacy[i]==2 and outputs['bad%d.log'%i] and normalize(outputs['bad%d.log'%i])==outputs['bad%d.log'%i] and b'\0' not in outputs['bad%d.log'%i] for i in range(len(old.BAD)))
    for i,(_,data,_) in enumerate(old.BAD):
        if outputs['bad%d.mk'%i]!=data:raise ValueError('Changed legacy negative fixture')
    boundaries=rows==expected_rows and not outputs['boundary-error.log'] and outputs['boundary-status.log']==b'0\n' and legacy_pass
    artifacts=[elf_record('unit%d.o'%i,outputs['unit%d.o'%i],1,[],[]) for i in range(34)]
    artifacts.append(elf_record('entry.o',outputs['entry.o'],1,['glyph_make_entry'],[]))
    artifacts += [elf_record(n,outputs[n],2 if n in ('make-native','make-copy','boundary','fixtures','made') else 1,
                            ['main'] if n in ('make-native','boundary','fixtures','made') else [],
                            old.fixture_proofs(outputs[n]) if n=='fixtures' else [])
                  for n in ('make-native','make-copy','boundary','fixtures','made','part.o','main.o','part-first.o')]
    apps=all(outputs['app-%d.log'%i]==b'MAKE_APP_OK\n' for i in (1,2,3))
    logs={n:dict(size=len(d),sha256=sha(d)) for n,d in outputs.items() if n[-4:]=='.log'}
    passed=(boundaries and apps and all(v['passed'] for v in artifacts)
            and outputs['make-native']==outputs['make-copy'] and not outputs['make-link.log']
            and not outputs['compile.log'] and not outputs['boundary-compile.log'] and not outputs['entry.log']
            and all(not outputs['unit%d.log'%i] for i in range(34))
            and not outputs['make-noop.log'] and not outputs['make-stale.log']
            and outputs['part.o']!=outputs['part-first.o'])
    report=dict(accepted=False,make_passed=passed,boundaries_passed=boundaries,cases=len(rows),
                apps_passed=apps,artifacts=artifacts,logs=logs,tools_installed=False,
                executable_sha256=sha(outputs['make-native']),legacy_negative_cases=len(old.BAD),
                lineage=source['makebuild']['lineage'],
                entry_test='Argument/environment vectors call renamed native main directly; file modes exec þe native make',
                scope='Bounded native rebuild and declared source/name checks; general builtin and output coverage remains open',
                source_sha256=digest(run+'/inputs/projections.json'),session_sha256=digest(run+'/guest/acceptance.json'))
    dest=run+'/guest/make-build-audit.json'
    if os.access(dest,os.F_OK):raise ValueError('Retained make build report')
    save(dest,report)
    print('MAKE_BUILD_PASSED='+str(passed)+' BOUNDARIES_PASSED='+str(boundaries)+' CASES='+str(len(rows)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base');p.add_argument('run',nargs='?');p.add_argument('number',type=int,nargs='?')
    p.add_argument('--audit',action='store_true');p.add_argument('--dry-run',type=int)
    a=p.parse_args()
    if a.dry_run is not None:
        s,f=plan(a.base,a.dry_run);print('INPUTS',len(f),'UNITS',len(s['makebuild']['units']),'CASES',len(cases()))
        for row in steps(s):print(*row)
    elif a.audit:audit(a.base,a.run,a.number)
    else:prepare(a.base,a.run,a.number)
    raise SystemExit(2)
