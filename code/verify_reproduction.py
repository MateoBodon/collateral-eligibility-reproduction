"""Run the article's existing arithmetic programs in this supplement."""
from pathlib import Path
import json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/reproduction';OUT.mkdir(parents=True,exist_ok=True)
summary={}
for name,count in [('multiple',38),('activity',26),('unique',14)]:
    p=subprocess.run([sys.executable,str(ROOT/'code'/('verify_'+name+'.py'))],check=True,capture_output=True,text=True)
    data=json.loads(p.stdout)
    assert data['status']=='PASS'
    observed=data.get('number_of_exact_checks',data.get('number_of_checks'))
    assert observed==count,(name,observed)
    if name=='multiple':assert data['unit_elasticity_polynomial_identity']
    (OUT/(name+'.json')).write_text(p.stdout)
    summary[name]={'status':'PASS','checks':observed}
summary['scope']='Arithmetic and algebra checks supporting the analytical proofs; no empirical estimates or root-search proof.'
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
