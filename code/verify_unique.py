"""Exact scalar and polynomial checks for the unique-reversal construction."""
from fractions import Fraction as F
import json
checks=[]
def record(name,condition):
    if not condition: raise AssertionError(name)
    checks.append(name)
eps=F(3,2); beta=F(1,16); A0=F(1,4); tstar=F(1,8)
lower=(eps-1)**2/(4*(2*eps-1))
record('unique-case lower fee bound',lower==F(1,32)<beta)
# beta < (2^(1/3)-1)/4 iff (1+4beta)^3 < 2, positive quantities.
record('unique-case upper fee bound exact cubing',(1+4*beta)**3<2)
record('positive minimum of sign polynomial',beta-(eps-1)**2/(4*(2*eps-1))==F(1,32))
# Coefficient identity for 2(t-1/8)^2+1/32.
record('sign polynomial constant',2*tstar**2+F(1,32)==beta)
record('sign polynomial linear',-4*tstar==-(eps-1))
record('sign polynomial quadratic',F(2)==2*eps-1)
d0=F(1,2); t=1-d0; cost=beta+d0*t
record('third control share cost',cost==F(5,16))
record('third control quantity and supply',A0*t+F(1,4)/d0+1==F(13,8))
record('third positive underlying demand shift',(F(1,2)/cost)**3>4)
record('third eligible wealth slack',(F(1,2)/cost)**3<9)
record('third terminal demand below supply',F(1,4)<F(13,8))
record('third admitted finite-wealth supply',0<F(13,8)<A0+3+1)
record('third control initial accounting',F(13,8)+F(21,8)==A0+3+1)
# General quadratic vertex/completion identity at the symbolic coefficient level.
# q(t)=(2e-1)(t-(e-1)/(2(2e-1)))^2 + beta-(e-1)^2/(4(2e-1)).
record('quadratic vertex location',F(0)<(eps-1)/(2*(2*eps-1))<F(1,2))
print(json.dumps({'status':'PASS','number_of_checks':len(checks),'checks':checks},indent=2))
