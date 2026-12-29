import json,zstandard,pathlib,sys
here=pathlib.Path(__file__).parent
logs=list((here/'sessions').rglob('session.jsonl.zstd'))
data=zstandard.ZstdDecompressor().stream_reader(logs[0].open('rb')).read().splitlines()
events=[json.loads(l) for l in data if l.endswith(b'}')]
events=[e for e in events if 'seq' in e and 'time' in e]
tc=[e for e in events if e['type']=='tool/call']
if tc:
    d=tc[0]['data']
    print('tool/call data keys:', sorted(d.keys()))
    print('ARGTYPE:', type(d.get('arguments')).__name__)
    print('RAW:', json.dumps(d.get('arguments'),ensure_ascii=False)[:400])
print('--- 工具调用台账 ---')
for e in events:
    if e['type']=='tool/call':
        d=e['data']
        try:
            a=d.get('arguments'); inp=json.loads(a) if isinstance(a,str) else (a or {})
        except Exception: inp={}
        detail=''
        if isinstance(inp,dict):
            fp=inp.get('file_path') or inp.get('path') or ''
            if fp: detail=str(fp)
            elif 'command' in inp: detail=str(inp['command'])[:110].replace('\n',' ')
            elif 'content' in inp: detail='content:'+str(inp['content'])[:60].replace('\n',' ')
            elif 'prompt' in inp: detail='prompt:'+str(inp['prompt'])[:60].replace('\n',' ')
        print('%6d %-12s %s' % (e['seq'], d.get('name','?'), detail[:120]))
print('--- read_image 调用结果 ---')
for e in events:
    if 200 < e['seq'] < 300 and e['type'].startswith('tool') and e['type']!='tool/call':
        s=json.dumps(e.get('data'),ensure_ascii=False)
        print(e['seq'], e['type'], s[:260])
print('--- todo 阶段线 ---')
for e in events:
    if e['type']=='todo/write':
        d=e['data']
        ph=[x['content'] for x in d.get('todos',[]) if x.get('status')=='in_progress']
        print('%6d >>> %s' % (e['seq'], ' / '.join(ph) if ph else '收尾'))
