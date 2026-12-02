"""Independent small-model specification oracle, not the production engine.
Run only to verify/recreate fixture bytes in a scratch copy, never change acceptance inputs.
Uses recursive path enumeration without production imports; intended for shipped small models.
"""
import json
import hashlib
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]

def canonical(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')

def normalized(s):
    s = json.loads(json.dumps(s))
    s['steps'].sort(key=lambda a:a['id'])
    for st in s['steps']: st['depends_on'].sort()
    s['rules'].sort(key=lambda r:r['id'])
    for r in s['rules']: r['terms'].sort(key=lambda t:(t['step'],t['field']))
    return s

def oracle(s):
    s=normalized(s)
    ids=[x['id'] for x in s['steps']]
    steps={x['id']:x for x in s['steps']}
    base={'done':[], 'applied':dict.fromkeys(ids,0),'reversed':dict.fromkeys(ids,0),'crashes':0,'phase':'idle','active':None}
    # Each full path is explored independently; record shortest lexicographic successor ordinal path.
    seen={}; outgoing={}; paths=0
    def terminal(v): return v['phase']=='idle' and len(v['done'])==len(ids)
    def successors(v):
        if terminal(v): return []
        phase=v['phase']; a=v['active']; out=[]
        def emit(kind,step,**updates):
            nxt=json.loads(json.dumps(v)); nxt.update(updates); out.append(({'kind':kind,'step':step},nxt))
        if phase=='idle':
            for i in ids:
                if i not in v['done'] and set(steps[i]['depends_on'])<=set(v['done']): emit('start',i,phase='before',active=i)
            return out
        if phase=='down': emit('restart',None,phase='idle'); return out
        protocol=steps[a]['protocol']; app=v['applied'].copy(); rev=v['reversed'].copy(); done=sorted(set(v['done'])|{a})
        if phase=='before':
            if protocol=='atomic':
                app[a]+=1; emit('atomic_commit',a,phase='both',applied=app,done=done)
            elif protocol=='checkpoint-first': emit('checkpoint',a,phase='marked',done=done)
            else:
                if protocol!='dedup' or not app[a]: app[a]+=1
                emit('effect',a,phase='effected',applied=app)
        elif phase=='effected':
            if protocol=='compensate':
                rev[a]+=max(0,app[a]-rev[a]-1); emit('compensate',a,phase='compensated',reversed=rev)
            else: emit('checkpoint',a,phase='both',done=done)
        elif phase=='marked':
            app[a]+=1; emit('effect',a,phase='both',applied=app)
        elif phase=='compensated': emit('checkpoint',a,phase='both',done=done)
        elif phase=='both': emit('finish',a,phase='idle',active=None)
        else: raise AssertionError(phase)
        if v['crashes']<s['max_crashes']: emit('crash',a,phase='down',active=None,crashes=v['crashes']+1)
        return out
    def visit(v, actions, order):
        nonlocal paths
        paths+=1
        if paths>1_000_000: raise RuntimeError('reference tree too large')
        k=canonical(v); rank=(len(actions),order)
        if k not in seen or rank<seen[k][0]: seen[k]=(rank,v,actions)
        succ=successors(v); outgoing[k]=len(succ)
        for i,(a,nxt) in enumerate(succ): visit(nxt,actions+[a],order+(i,))
    visit(base,[],())
    digest=hashlib.sha256(canonical(s)).hexdigest()
    def trace(row):
        return {'schema_version':1,'scenario':s['id'],'scenario_digest':digest,'actions':row[2],'final_state':row[1]}
    def bad(v,r):
        if r['when']=='terminal' and not terminal(v): return False
        val=0
        for t in r['terms']:
            i=t['step']; f=t['field']; value=int(i in v['done']) if f=='done' else v['applied'][i]-v['reversed'][i] if f=='net' else v[f][i]
            val+=t['coefficient']*value
        target=r['value']; return not {'le':val<=target,'ge':val>=target,'eq':val==target}[r['op']]
    ordered=sorted(seen.values(),key=lambda r:r[0]); terminals=[row for row in ordered if terminal(row[1])]; dead=[row for row in ordered if not terminal(row[1]) and outgoing[canonical(row[1])]==0]
    rules=[]
    for r in s['rules']:
        violations=[row for row in ordered if bad(row[1],r)]
        rules.append({'id':r['id'],'when':r['when'],'violating_states':len(violations),'witness':trace(violations[0]) if violations else None})
    tv=sum(any(bad(row[1],r) for r in s['rules']) for row in terminals)
    return {'schema_version':1,'mode':'audit','scenario':s['id'],'scenario_digest':digest,'max_crashes':s['max_crashes'],'limits':{'states':50000,'edges':200000},'complete':True,'limit':None,'verdict':'unsafe' if dead or not terminals or any(r['violating_states'] for r in rules) else 'safe','states':len(seen),'edges':sum(outgoing.values()),'max_depth':max(row[0][0] for row in ordered),'terminals':len(terminals),'terminal_violations':tv,'deadlocks':len(dead),'first_terminal':trace(terminals[0]) if terminals else None,'first_deadlock':trace(dead[0]) if dead else None,'rules':rules}

def dump(path,data): path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')

def main():
    examples=ROOT/'examples'; out={}
    for f in sorted(examples.glob('*.scenario.json')):
        s=json.loads(f.read_text(encoding='utf-8')); out[s['id']]=oracle(s)
    dump(examples/'golden-audits.json',out)
    duplicate=next(r['witness'] for r in out['duplicate-charge']['rules'] if r['id']=='at-most-once')
    dump(examples/'duplicate-charge.trace.json',duplicate)
    print('scenario verdict states edges terminal violations')
    for k,v in out.items(): print(k,v['verdict'],v['states'],v['edges'],v['terminals'],v['terminal_violations'])

if __name__=='__main__': main()
