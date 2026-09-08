"""Exact arithmetic for the two multiple-equilibrium constructions.
The article appendices contain the proofs; no equilibrium root search is used.
"""
from fractions import Fraction as F
from pathlib import Path
import json
OUT=Path(__file__).resolve().parents[1]/'work/reproduction'
OUT.mkdir(parents=True,exist_ok=True)
# Exact trivariate polynomial identity for the unit-elasticity control.
def clean(p): return {k:v for k,v in p.items() if v}
def c(x): return clean({(0,0,0):F(x)})
def add(*args):
 out={}
 for p in args:
  for k,v in p.items(): out[k]=out.get(k,F(0))+v
 return clean(out)
def scale(p,x): return clean({k:v*x for k,v in p.items()})
def mul(p,q):
 out={}
 for k,v in p.items():
  for j,w in q.items():
   idx=tuple(a+b for a,b in zip(k,j));out[idx]=out.get(idx,F(0))+v*w
 return clean(out)
b={(1,0,0):F(1)};d={(0,1,0):F(1)};f={(0,0,1):F(1)}
T=add(c(1),scale(mul(b,d),-1));cost=add(f,mul(d,T))
lhs=add(mul(b,cost),scale(mul(T,add(scale(mul(b,d),2),c(-1))),-1))
assert lhs==add(mul(b,f),mul(T,T))
checks=[]
def record(name,lhs,op,rhs):
 assert {'=':lhs==rhs,'<':lhs<rhs,'>':lhs>rhs}[op],name
 checks.append(dict(name=name,left=str(lhs),relation=op,right=str(rhs)))
B,FEE,A0,WE=F(1),F(1,16),F(1,4),F(2)
ADOPT,MID,HALF,EXIT,S=F(1,4),F(3,4),F(1,2),F(1),F(9,16)
def weight(delta): return max(F(0),1-B*delta)
def share_cost(delta): return FEE+delta*weight(delta)
def eligible(cost): return min(WE,(1/(4*cost))**4)
def ineligible(delta,coef,wealth): return min(wealth,coef/delta)
def demand(delta,coef,wealth,adopted):
 t=weight(delta)
 return A0*t+ineligible(delta,coef,wealth)+(t*eligible(share_cost(delta)) if adopted else eligible(delta))
record('adoption_indifference',share_cost(ADOPT),'=',ADOPT)
record('strict_adoption_at_witness',share_cost(MID),'<',MID)
record('eligible_wealth_slack',eligible(share_cost(MID)),'<',WE)
record('original_ineligible_wealth_binding',F(1,4)/MID,'>',F(1,4))
summary=[]
for label,coef,wi,left_endpoint,right_endpoint,slope,crit in [
 ('original',F(1,4),F(1,4),F(19,16),F(1,4),F(3,4),F(5,2)),
 ('responsive',F(3,16),F(1,2),F(23,16),F(3,16),F(5,12),F(19,6))]:
 t=weight(MID);cost=share_cost(MID);m=eligible(cost)
 di=ineligible(MID,coef,wi)
 di_prime=F(0) if coef/MID>wi else -coef/MID**2
 m_cost_prime=-4*m/cost
 cprime=1-2*B*MID
 derivative=-B*(A0+m)+di_prime+t*m_cost_prime*cprime
 threshold=cost*(B*(A0+m)-di_prime)/(t*m*(2*B*MID-1))
 record(label+'_clears_at_fixed_witness',demand(MID,coef,wi,True),'=',S)
 record(label+'_demand_derivative',derivative,'=',slope)
 record(label+'_demand_derivative_positive',derivative,'>',F(0))
 record(label+'_elasticity_boundary',threshold,'=',crit)
 record(label+'_elasticity_exceeds_boundary',F(4),'>',threshold)
 record(label+'_adopted_left_endpoint',demand(ADOPT,coef,wi,True),'=',left_endpoint)
 record(label+'_adopted_right_endpoint',demand(EXIT,coef,wi,True),'=',right_endpoint)
 record(label+'_left_endpoint_above_supply',left_endpoint,'>',S)
 record(label+'_right_endpoint_below_supply',right_endpoint,'<',S)
 # Explicit balance-sheet accounting at the witnessed equilibrium.
 fund_aum=A0+m; bills=di+t*fund_aum
 repo=(wi-di)+(WE-m)+(1-t)*fund_aum
 record(label+'_bill_clearing',bills,'=',S)
 record(label+'_consolidated_initial_wealth',bills+repo,'=',A0+WE+wi)
 if label=='original':
  control=demand(F(2,5),coef,wi,False)
  record('original_control_2over5',control,'=',S-F(203,20480))
  record('original_control_upper_bound_below_supply',control,'<',S)
  record('original_control_adoption',demand(ADOPT,coef,wi,False),'=',F(23,16))
  half=demand(HALF,coef,wi,True)
  record('original_eligible_half',half,'=',F(2899,5000))
  record('original_eligible_half_margin',half-S,'=',F(173,10000))
  record('original_control_exit_below_supply',demand(EXIT,coef,wi,False),'<',S)
  record('original_all_selection_gap_bounds',HALF-F(2,5),'=',F(1,10))
 else:
  record('responsive_control_at_half',demand(HALF,coef,wi,False),'=',S)
  half=demand(HALF,coef,wi,True)
  record('responsive_eligible_half',half,'=',F(881,1250))
  record('responsive_eligible_half_margin',half-S,'=',F(1423,10000))
  record('responsive_ineligible_derivative',di_prime,'=',F(-1,3))
  # All eligible roots are >1/2, so their uncapped I demand is <=3/8<1/2.
  record('responsive_ineligible_interior_for_all_eligible_roots',coef/HALF,'<',wi)
 summary.append(dict(case=label,fixed_supply=str(S),witness_spread=str(MID),
  fund_aum=str(fund_aum),fund_bills=str(t*fund_aum),ineligible_bills=str(di),
  demand_derivative=str(derivative),local_elasticity_threshold=str(threshold)))
result=dict(status='PASS',number_of_exact_checks=len(checks),unit_elasticity_polynomial_identity=True,summary=summary,checks=checks,
 limits='Exact frozen-point arithmetic and symbolic identity only; analytic proofs supply existence, root count, global ordering and elasticity control. No roots, grid, additional case, or economic estimation.')
(OUT/'audit_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))
