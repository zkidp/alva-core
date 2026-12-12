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


TOKEN_LIMIT = 150_000


class CellStop(RuntimeError):
    def __init__(self, status, reason):
        super().__init__(reason)
        self.status = status


class Navigator:
    def __init__(self, call, arm, token_count, initial_tokens):
        self.call_tool=call; self.arm=arm; self.calls=[]; self.reads=[]
        self.entities=[]; self.known=[]; self.seen=set()
        self.token_count = token_count
        self.tokens = initial_tokens
        self.rejections = []
        self.view = None

    def call(self,name,args):
        if self.tokens > TOKEN_LIMIT:
            raise CellStop("EXCEEDED", "INPUT_TOKEN_LIMIT_150000")
        reply=self.call_tool(name,args)
        self.calls.append({'name':name,'arguments':args.copy(),'reply':reply})
        self.tokens += self.token_count(reply.encode())
        if self.tokens > TOKEN_LIMIT:
            raise CellStop('EXCEEDED', 'INPUT_TOKEN_LIMIT_150000')
        if reply.startswith('{'):
            value=json.loads(reply)
            if value.get('status')=='REJECTED':self.rejections.append(value.get('reason'))
        return reply

    def pages(self,name,args,native=False):
        result = []
        current = args.copy()
        native_pages = set()
        while True:
            reply = self.call(name, current)
            chunks = []
            byte_offset = 0
            while True:
                header, _, body = reply.partition('\n')
                paged = header.startswith('code ')
                chunks.append(body if paged else reply)
                continuation = re.search(r' next=(\d+)$', header) if paged else None
                if not continuation:
                    break
                next_offset = int(continuation[1])
                reported = re.search(r' offset=(\d+)(?: next=\d+)?$', header)
                if (not body or not reported or int(reported[1]) != byte_offset
                        or next_offset != byte_offset + len(body.encode())):
                    raise CellStop('INCOMPLETE', f'BYTE_PAGINATION_NO_PROGRESS:{name}')
                handle = header.split()[1]
                reply = self.call('continue_result', {'handle':handle,'offset':next_offset})
                expected = re.match(r'code (\S+) .* offset=(\d+)(?: next=\d+)?$', reply.partition('\n')[0])
                if not expected or expected[1] != handle or int(expected[2]) != next_offset:
                    raise CellStop('INCOMPLETE', f'BYTE_PAGINATION_INVALID_CONTINUATION:{name}')
                byte_offset = next_offset
            content = ''.join(chunks)
            result.append(content)
            if not native:
                break
            try:
                page = json.loads(content)
                position = page.get('next_offset')
            except (json.JSONDecodeError, AttributeError):
                raise CellStop('INCOMPLETE', f'NATIVE_PAGINATION_INVALID_REPLY:{name}') from None
            if position is None:
                if 'offset' in current and not page.get('matches'):
                    raise CellStop('INCOMPLETE', f'NATIVE_PAGINATION_INVALID_CONTINUATION:{name}')
                break
            matches = page.get('matches')
            if (type(position) is not int or position <= current.get('offset', 0)
                    or not matches or content in native_pages):
                raise CellStop('INCOMPLETE', f'NATIVE_PAGINATION_NO_PROGRESS:{name}')
            native_pages.add(content)
            current = {**args, 'offset': position}
        return '\n'.join(result)

    def remember(self,symbol,kind='function'):
        if (symbol,kind) not in self.known:self.known.append((symbol,kind))

    def read_candidates(self,candidates):
        for kind, identity, extra in candidates:
            key=(kind,identity)
            if key in self.seen:continue
            self.seen.add(key)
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

    def locate(self,clue):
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
        self.read_candidates(candidates)

    def run(self,text,category):
        revision=json.loads(self.call('revision',{}))
        self.view=revision['view_id']; selected=clues(text)
        if category=='L':
            target=re.search(FQ,text)[0]; module,name=target.rsplit('.',1)
            if self.arm=='N':self.read_candidates([('function',target,None)])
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
            for clue in selected:self.locate(clue)
            if category=='X':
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
                    self.read_candidates(candidates)
        return self.evidence(text)

    def evidence(self,text):
        return {'clues':clues(text),'view_id':self.view,'calls':self.calls,'reads':self.reads,
                'entities':self.entities,'rejections':self.rejections}


def freeze(record):
    data=json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    return data,hashlib.sha256(data).hexdigest()
