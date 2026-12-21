import numpy as np

def simulate_trigrid(n=3):
    # Random conductances for the three intersection sets
    Gab = np.random.rand(n, n) 
    Gbc = np.random.rand(n, n)
    Gac = np.random.rand(n, n)

    # Input vector Va
    Va = np.random.rand(n)
    
    # Scenario 1: Standard Crossbar (Only Gab)
    # Ib_standard = Gab @ Va
    
    # Scenario 2: Tri-grid with floating layer C
    # We solve for Vc using KCL:
    # Sum_{i} Gac[i,k](Va[i] - Vc[k]) + Sum_{j} Gbc[k,j](Vc[k] - Vb[j]) = 0
    # Assume Vb = 0 (grounded outputs)
    
    # Vc[k] * (Sum_i Gac[i,k] + Sum_j Gbc[k,j]) = Sum_i Gac[i,k] * Va[i]
    Vc = np.zeros(n)
    for k in range(n):
        numerator = np.dot(Gac[:, k], Va)
        denominator = np.sum(Gac[:, k]) + np.sum(Gbc[k, :])
        Vc[k] = numerator / denominator
        
    # Now calculate Ib:
    # Ib[j] = Sum_i Gab[i,j]*Va[i] + Sum_k Gbc[k,j]*Vc[k]
    Ib_trigrid = (Gab.T @ Va) + (Gbc.T @ Vc)
    
    # Standard calculation for comparison
    Ib_standard = Gab.T @ Va
    
    return Ib_standard, Ib_trigrid

s, t = simulate_trigrid()
print(f"Standard Crossbar Output: {s}")
print(f"Tri-Grid Output (with Layer C): {t}")
print(f"Difference (Contribution of Layer C): {t - s}")
