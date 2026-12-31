"""Demonstrate why an authentic old rule does not authorize a current decision.

This is a fictional preliminary screening gate, not a grant program.
The current pin is supplied by a trusted reviewer, not guessed from retrieval.
Only the actual CLI replay and mounted MCP read are evidence.
"""
from datetime import datetime, timezone
import hashlib,json,os,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parent
def date(s):
    x=datetime.fromisoformat(s.replace('Z','+00:00'))
    if x.tzinfo is None:raise ValueError('timezone required')
    return x.astimezone(timezone.utc)
def classify(rule, applicant, now):
    failures=[];missing=[]
    for field,check in {
        'employees':lambda x:type(x) is int and 0<=x<=rule['max_employees'],
        'request_usd':lambda x:type(x) is int and 0<x<=rule['max_request_usd'],
        'months_open':lambda x:type(x) is int and x>=rule['minimum_months_open'],
        'region':lambda x:x==rule['allowed_region'],
        'owner_consent':lambda x:x is True,
    }.items():
        if field not in applicant or applicant[field] is None:missing.append(field)
        elif not check(applicant[field]):failures.append(field)
    if date(now)>=date(rule['deadline_utc']):failures.append('deadline')
    return {'status':'NOT_READY' if failures else 'HOLD' if missing else 'PRELIMINARY_PASS',
            'rule_revision':rule['revision'],'failed':failures,'missing':missing}
def verified_rule(directory, receiver, active_pin):
    pack=directory/'skills.v5';receipt=directory/'receipt.json'
    # Fresh replay; never trust stored verify.json or search/get outputs as authority.
    env={**os.environ,'HOME':str(receiver)}
    proc=subprocess.run([str(ROOT/'node_modules/.bin/knolo'),'receipt','verify',str(receipt),'--pack',str(pack)],capture_output=True,text=True,timeout=15,env=env)
    if proc.returncode!=0:raise ValueError('receipt replay failed')
    verify=json.loads(proc.stdout)
    if verify.get('ok') is not True or verify.get('integrity')!='record-and-replay' or verify.get('decision')!='allow':raise ValueError('receipt replay failed')
    if any(verify.get(k)!=active_pin[k] for k in ('byteSha256','stateRoot')):return None,'STALE_RULE'
    if hashlib.sha256((receiver/'image/skills.v5').read_bytes()).hexdigest()!=verify['byteSha256']:raise ValueError('wrong mounted bytes')
    data=json.loads(receipt.read_text())['receipt']
    hits=data['authorization']['allowedHits']
    ids=[x['objectId'] for x in hits if x['kind']=='chunk']
    if len(ids)==0 or len(ids)>5:raise ValueError('unexpected evidence coverage')
    p=subprocess.Popen([str(ROOT/'node_modules/.bin/knolo-mcp'),'--config',str(receiver/'knolo-mcp.json')],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    def call(id,method,params):
        p.stdin.write(json.dumps({'jsonrpc':'2.0','id':id,'method':method,'params':params})+'\n');p.stdin.flush()
        res=json.loads(p.stdout.readline())
        if res.get('id')!=id or 'error' in res:raise ValueError('MCP error')
        return res['result']
    try:
        call(1,'initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'lantern-gate','version':'1'}})
        p.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n');p.stdin.flush()
        rules=[]
        for i,obj in enumerate(ids,2):
            result=call(i,'tools/call',{'name':'knolo_get','arguments':{'imageId':'skills','objectId':obj,'stateRoot':verify['stateRoot']}})['structuredContent']
            if result['objectId']!=obj or result['stateRoot']!=verify['stateRoot']:raise ValueError('wrong read')
            rules.extend(json.loads(s.removeprefix('RULE_JSON: ')) for s in result['content'].splitlines() if s.startswith('RULE_JSON: '))
        if len(rules)!=1:raise ValueError('ambiguous rule')
        rule=rules[0]
        if rule['program']!='Fictional Lantern Workshop Grant':raise ValueError('wrong program')
        return rule,'VERIFIED_RULE'
    finally:
        p.terminate();p.wait(timeout=5)
        for stream in (p.stdin,p.stdout,p.stderr):stream.close()
def demo():
    # In this fictional example a trusted reviewer designates version 2 as current.
    active=json.loads((ROOT/'trusted-current-demo.json').read_text())
    applicant={'employees':17,'request_usd':12000,'months_open':24,'region':'North Hollow','owner_consent':True}
    now='2027-01-20T12:00:00Z'
    result={}
    for rev in (1,2):
        rule,status=verified_rule(ROOT/f'proof/v{rev}',ROOT/f'sandbox-home/receiver{rev}',active)
        result[f'version_{rev}']={'status':status} if rule is None else classify(rule,applicant,now)
    return result
if __name__=='__main__':print(json.dumps(demo(),indent=2))
