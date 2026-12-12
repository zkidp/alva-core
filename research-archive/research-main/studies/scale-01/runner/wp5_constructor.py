"""Registered public-only navigation. No filesystem, evaluator or answer access."""
import hashlib
import json
import re

FQ = r'[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)+'
WORD = r'[A-Za-z_][A-Za-z_0-9]{3,}'


def clues(text):
    first = [(m.start(),m.group()) for m in re.finditer(FQ,text)]
    quoted = [(m.start(),m.group(1) or m.group(2)) for m in re.finditer(r'`([^`\r\n]+)`|"([^"\r\n]+)"',text)]
    rest = sorted([(m.start(),m.group()) for m in re.finditer(WORD,text)], key=lambda x:(-len(x[1]),x[0]))
    result=[]
    for _, item in sorted(first+quoted,key=lambda x:x[0])+rest:
        item=item.strip()
        if 3<=len(item.encode())<=80 and item not in result:
            result.append(item)
        if len(result)==8:break
    return result


def regex_word(text):
    return r'(?<![A-Za-z0-9_])'+re.escape(text)+r'(?![A-Za-z0-9_])'


def complete_function(text,name):
    # Only evidence returned through tools is inspected; quoted braces ignored.
    m=re.search(r'\bfn\s+'+re.escape(name)+r'\s*\(',text)
    if not m:return False
    quoted=False; escaped=False; depth=0; opened=False
    for ch in text[m.end():]:
        if quoted:
            if escaped:escaped=False
            elif ch=='\\':escaped=True
            elif ch=='"':quoted=False
        elif ch=='"':quoted=True
        elif ch=='{':depth+=1; opened=True
        elif ch=='}':
            depth-=1
            if opened and depth==0:return True
    return False


class Navigator:
    def __init__(self, call, arm):
        self.call_tool=call; self.arm=arm; self.calls=[]; self.reads=[]
        self.entities=[]; self.known=[]; self.seen=set()
        self.cap_hits=[]; self.truncations=[]; self.rejections=[]

    def call(self,name,args):
        reply=self.call_tool(name,args)
        self.calls.append({'name':name,'arguments':args.copy(),'reply':reply})
        if reply.startswith('{'):
            value=json.loads(reply)
            if value.get('status')=='REJECTED':self.rejections.append(value.get('reason'))
        return reply

    def pages(self,name,args,native=False):
        consumed=0; result=[]; current=args.copy()
        while True:
            reply=self.call(name,current); consumed+=1
            chunks=[]
            while True:
                header,_,body=reply.partition('\n')
                chunks.append(body if header.startswith('code ') else reply)
                continuation=re.search(r' next=(\d+)',header) if header.startswith('code ') else None
                if not continuation:break
                if consumed==4:
                    self.truncations.append({'tool':name,'arguments':args,'kind':'byte_pages'})
                    break
                handle=header.split()[1]
                reply=self.call('continue_result',{'handle':handle,'offset':int(continuation[1])}); consumed+=1
            content=''.join(chunks); result.append(content)
            if not native:break
            try:position=json.loads(content).get('next_offset')
            except json.JSONDecodeError:position=None
            if position is None:break
            if consumed==4:
                self.truncations.append({'tool':name,'arguments':args,'kind':'native_pages'})
                break
            current={**args,'offset':position}
        return '\n'.join(result)

    def remember(self,symbol,kind='function'):
        if (symbol,kind) not in self.known:self.known.append((symbol,kind))

    def read_candidates(self,candidates,budget):
        for kind, identity, extra in candidates:
            key=(kind,identity)
            if key in self.seen:continue
            if len(budget)>=12:
                if 'candidate_12' not in self.cap_hits:self.cap_hits.append('candidate_12')
                continue
            self.seen.add(key); budget.append(key)
            if kind=='window':
                path,start=identity
                code=self.pages('read',{'path':path,'start':start,'count':120})
                self.reads.append({'path':path,'start':start,'code':code})
                module=re.search(r'\bmodule\s+('+FQ+r')\s+version',code)
                if module:
                    for name in re.findall(r'\bfn\s+([A-Za-z_][A-Za-z_0-9]*)\s*\(',code):
                        if complete_function(code,name):self.remember(module[1]+'.'+name)
            else:
                code=self.pages('read_target' if kind=='function' else 'read_type',
                                {'function':identity} if kind=='function' else {'name':identity})
                if not code.startswith('{"status": "REJECTED"'):
                    self.entities.append(identity); self.remember(identity,kind)
                self.reads.append({'entity':identity,'code':code})

    def locations(self,content):
        return [('window',(m[1],1+120*((int(m[2])-1)//120)),None)
                for m in re.finditer(r'^([^\r\n]+?):(\d+)(?::\d+)?[: ]',content,re.M)]

    def n_candidates(self,content):
        # Read only public identities, even when the final JSON byte page is cut.
        return [('function',m[1],None) for m in re.finditer(r'"function"\s*:\s*"('+FQ+r')"',content)]

    def locate(self,clue,budget):
        if self.arm=='N':
            content=self.pages('search_functions',{'query':clue},native=True)
            candidates=self.n_candidates(content)
        elif self.arm=='T1' and re.fullmatch(FQ,clue):
            content=self.pages('definition',{'symbol':clue})
            for m in re.finditer(r' (function|type) ('+FQ+r')',content):self.remember(m[2],m[1])
            candidates=self.locations(content)
        else:
            content=self.pages('search',{'pattern':regex_word(clue)})
            candidates=self.locations(content)
        self.read_candidates(candidates,budget)

    def run(self,text,category):
        revision=json.loads(self.call('revision',{}))
        self.view=revision['view_id']; selected=clues(text)
        if category=='L':
            target=re.search(FQ,text)[0]; module,name=target.rsplit('.',1)
            if self.arm=='N':self.read_candidates([('function',target,None)],[])
            else:
                if self.arm=='T1':
                    result=self.pages('definition',{'symbol':target})
                    locations=list(re.finditer(r'^([^\r\n]+?):(\d+):\d+ function '+re.escape(target)+r'$',result,re.M))
                    start=int(locations[0][2]) if locations else None
                else:
                    result=self.pages('search',{'pattern':r'^module '+re.escape(module)+r'\b'})
                    locations=list(re.finditer(r'^([^\r\n]+?):(\d+):',result,re.M)); start=1
                if locations:
                    path=locations[0][1]; chunks=[]
                    for index in range(2 if self.arm=='T1' else 4):
                        code=self.pages('read',{'path':path,'start':start+120*index,'count':120})
                        self.reads.append({'path':path,'start':start+120*index,'code':code}); chunks.append(code)
                        if complete_function(''.join(chunks),name):break
        else:
            for fq in re.findall(FQ,text):self.remember(fq)
            budget=[]
            for clue in selected:self.locate(clue,budget)
            if category=='X':
                budget=[]
                # Snapshot the first four public identities before expansion.
                for symbol,kind in self.known[:4]:
                    if self.arm=='N':
                        content=self.pages('search_functions',{'query':symbol,'impact':kind},native=True)
                        candidates=self.n_candidates(content)
                    elif self.arm=='T1':
                        content=self.pages('references',{'symbol':symbol,'kind':kind})
                        candidates=self.locations(content)
                    else:
                        content=self.pages('search',{'pattern':regex_word(symbol.rsplit('.',1)[-1])})
                        candidates=self.locations(content)
                    self.read_candidates(candidates,budget)
        return {'clues':selected,'view_id':self.view,'calls':self.calls,'reads':self.reads,
                'entities':self.entities,'candidate_cap_triggered':bool(self.cap_hits),
                'page_cap_triggered':bool(self.truncations),'truncations':self.truncations,
                'rejections':self.rejections}


def freeze(record):
    data=json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    return data,hashlib.sha256(data).hexdigest()
