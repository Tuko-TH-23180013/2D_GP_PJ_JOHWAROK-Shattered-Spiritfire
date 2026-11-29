"""Explicit local-only message rewrite after the agreed production boundary.

Preserves trees, author/committer metadata and commit count. No push.
"""
import re
import subprocess
import sys

BOUNDARY='aa0a534d21a29a71c59122afd17d7356cf1e3ce8'
BACKUP='refs/heads/backup/before-production-labels-20261129'


def git(*args,data=None):
    return subprocess.check_output(['git',*args],input=data)


def message(value):
    text=value.decode('utf-8')
    text=text.replace('공양 제단 데모로 교체','공양 제단으로 교체')
    text=re.sub(r'데모\s*','',text)
    text=re.sub(r' +\n','\n',text)
    return text.encode('utf-8')


def main():
    old=git('rev-parse','refs/heads/main').strip().decode()
    commits=git('rev-list','--reverse','--topo-order',BOUNDARY+'..'+old).decode().split()
    changed=0
    for oid in commits:
        raw=git('cat-file','commit',oid)
        body=raw.split(b'\n\n',1)[1]
        changed+=message(body)!=body
    print('Commits after boundary:',len(commits),'messages to change:',changed,flush=True)
    if '--apply' not in sys.argv:return
    assert git('branch','--show-current').strip()==b'main'
    assert not git('diff','--name-only').strip() and not git('diff','--cached','--name-only').strip()
    git('update-ref',BACKUP,old,'0'*40)
    mapping={}
    for oid in commits:
        raw=git('cat-file','commit',oid)
        headers,body=raw.split(b'\n\n',1)
        lines=[]
        for line in headers.splitlines():
            if line.startswith(b'parent '):
                parent=line[7:].decode()
                line=b'parent '+mapping.get(parent,parent).encode()
            lines.append(line)
        new=b'\n'.join(lines)+b'\n\n'+message(body)
        mapping[oid]=git('hash-object','-t','commit','-w','--stdin',data=new).strip().decode()
    head=mapping.get(old,old)
    assert git('rev-parse',old+'^{tree}')==git('rev-parse',head+'^{tree}')
    assert git('rev-list','--count',BOUNDARY+'..'+old)==git('rev-list','--count',BOUNDARY+'..'+head)
    git('update-ref','-m','Reword production development commit messages','refs/heads/main',head,old)
    print('Verified same tree/count. Backup:',BACKUP,'New HEAD:',head,flush=True)


if __name__=='__main__':main()
