import sympy as sp
# Y junction: three identical weakly nonlinear branches (I = g1 v + g2 v^2) to a floating center
Va,Vb,Vc,x,g1,g2,e=sp.symbols('Va Vb Vc x g1 g2 epsilon')
f=lambda v: g1*v+g2*v**2
# perturbative center voltage
V=[e*Va,e*Vb,e*Vc]
x0=sum(V)/3; xs=x0+sp.Symbol('d2')*e**2
eq=sp.expand(sum(f(v-xs) for v in V)); d2=sp.solve(sp.series(eq,e,0,3).removeO().coeff(e,2),sp.Symbol('d2'))[0]
xc=x0+d2*e**2
Ia=sp.expand(sp.series(f(V[0]-xc),e,0,3).removeO()).coeff(e,2)
print("2nd-order current into a:", sp.factor(Ia))
print("coefficient of Vb*Vc:", sp.expand(Ia).coeff(Vb).coeff(Vc))
