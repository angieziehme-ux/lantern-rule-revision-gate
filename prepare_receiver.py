"""Recreate local read-only mounts using the original saved synthetic artifacts."""
import json,os,pathlib,subprocess,shutil,hashlib
from gate import ROOT
for rev in (1,2):
    p=ROOT/f'proof/v{rev}';r=ROOT/f'sandbox-home/receiver{rev}'
    for d in (r/'image',r/'audit'):d.mkdir(parents=True,exist_ok=True)
    pack=r/'image/skills.v5'
    bundle=json.loads((p/'receipt.json').read_text())
    if hashlib.sha256((p/'skills.v5').read_bytes()).hexdigest()!=bundle['pack']['byteSha256']:raise RuntimeError('bad pack digest')
    if not pack.exists():shutil.copyfile(p/'skills.v5',pack)
    if pack.read_bytes()!=(p/'skills.v5').read_bytes():raise RuntimeError('existing mount has different bytes')
    policy=r/'image/policy.json'
    if not policy.exists():policy.write_text(json.dumps(bundle['policy']))
    if json.loads(policy.read_text())!=bundle['policy']:raise RuntimeError('existing mount policy mismatch')
    config=r/'knolo-mcp.json'
    if not config.exists():
        subprocess.run([str(ROOT/'node_modules/.bin/knolo'),'mount','add','sha256:'+bundle['pack']['byteSha256'],'--path',str(pack),'--policy',str(policy),'--config',str(config),'--id','skills','--agent','lantern-reviewer','--audit-dir',str(r/'audit')],env={**os.environ,'HOME':str(r)},check=True,timeout=15)
