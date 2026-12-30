import math
from scipy.stats import binom, norm

def exact_mcnemar_p_value(b, c):
    """Exact two-sided p-value for McNemar test with b baseline-wins and c E1-wins."""
    d = b + c
    if d == 0:
        return 1.0
    k = min(b, c)
    # Exact two-sided p-value is 2 * P(X <= k) for X ~ Bin(d, 0.5)
    # (when k < d/2; if k == d/2, p = 1.0)
    p_val = 2.0 * binom.cdf(k, d, 0.5)
    return min(1.0, float(p_val))

def print_exact_splits():
    print("=== EXACT TWO-SIDED MCNEMAR BINOMIAL TEST P-VALUES ===")
    splits = [
        (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (0, 8), (0, 9), (0, 10),
        (1, 4), (1, 5), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10),
        (2, 6), (2, 7), (2, 8), (2, 9), (2, 10),
        (3, 8), (3, 9), (3, 10)
    ]
    for b, c in splits:
        d = b + c
        net = c - b
        p = exact_mcnemar_p_value(b, c)
        sig = "REJECT H0 (p < 0.05)" if p < 0.05 else "Fail to reject (p >= 0.05)"
        print(f"E1-win: {c:2d}, Base-win: {b:2d} | D = {d:2d} | Net = {net:+2d} | p = {p:.5f} | {sig}")

def prospective_power(N, p01, p10, alpha=0.05):
    """
    Exact prospective power of exact McNemar test for sample size N,
    where p01 = P(E1=1, Base=0) and p10 = P(E1=0, Base=1).
    """
    pD = p01 + p10
    if pD == 0:
        return 0.0
    pi = p01 / pD
    
    total_power = 0.0
    for d in range(N + 1):
        prob_d = binom.pmf(d, N, pD)
        for c in range(d + 1):
            prob_c_given_d = binom.pmf(c, d, pi)
            b = d - c
            p_val = exact_mcnemar_p_value(b, c)
            if p_val < alpha:
                total_power += prob_d * prob_c_given_d
    return total_power

def newcombe_paired_ci(a, b, c, d_count, alpha=0.05):
    """
    Newcombe's Method 10 for paired binomial proportions (Newcombe 1998, Stat in Med 17:2635-2650).
    Table:
              E1=1   E1=0
      Base=1    a      b
      Base=0    c      d_count
    Difference theta = p_E1 - p_Base = (a+c)/n - (a+b)/n = (c - b)/n
    """
    n = a + b + c + d_count
    p1 = (a + c) / n  # E1
    p2 = (a + b) / n  # Base
    theta_hat = p1 - p2
    
    z = norm.ppf(1 - alpha / 2.0)
    z2 = z * z
    
    # Wilson score limits for p1
    denom1 = 2 * (n + z2)
    center1 = (2 * n * p1 + z2) / denom1
    delta1 = z * math.sqrt(z2 + 4 * n * p1 * (1 - p1)) / denom1
    l1 = max(0.0, center1 - delta1)
    u1 = min(1.0, center1 + delta1)
    
    # Wilson score limits for p2
    denom2 = 2 * (n + z2)
    center2 = (2 * n * p2 + z2) / denom2
    delta2 = z * math.sqrt(z2 + 4 * n * p2 * (1 - p2)) / denom2
    l2 = max(0.0, center2 - delta2)
    u2 = min(1.0, center2 + delta2)
    
    # Sample correlation phi
    denom_phi = math.sqrt((a + b) * (c + d_count) * (a + c) * (b + d_count))
    if denom_phi == 0:
        phi = 0.0
    else:
        phi = (a * d_count - b * c) / denom_phi
        
    # Method 10 lower and upper limits
    # L = theta_hat - sqrt((p1 - l1)^2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2)^2)
    # U = theta_hat + sqrt((u1 - p1)^2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2)^2)
    term_L = (p1 - l1)**2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2)**2
    term_U = (u1 - p1)**2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2)**2
    
    L = theta_hat - math.sqrt(max(0.0, term_L))
    U = theta_hat + math.sqrt(max(0.0, term_U))
    
    return theta_hat, (l1, u1), (l2, u2), phi, (L, U)

def run_scenarios():
    print_exact_splits()
    
    print("\n=== PROSPECTIVE POWER ANALYSIS AT N = 25 ===")
    scenarios = [
        ("Conservative (P_base=0.24, P_E1=0.28, Delta=+0.04)", 0.08, 0.04),
        ("Moderate (P_base=0.24, P_E1=0.32, Delta=+0.08)", 0.12, 0.04),
        ("Substantial (P_base=0.24, P_E1=0.36, Delta=+0.12)", 0.16, 0.04),
        ("Large (P_base=0.24, P_E1=0.40, Delta=+0.16)", 0.20, 0.04),
        ("Very Large (P_base=0.24, P_E1=0.44, Delta=+0.20)", 0.24, 0.04),
        ("Diagnostic Edge-Case Sweep (P_base=0.00, P_E1=0.24, Delta=+0.24)", 0.24, 0.00),
    ]
    for desc, p01, p10 in scenarios:
        pwr = prospective_power(25, p01, p10)
        net = p01 - p10
        print(f"{desc:65s} | p_discord={p01+p10:.2f} | Net={net:+.2f} | Power: {pwr*100:5.1f}%")
        
    print("\n=== NEWCOMBE METHOD 10 WORKED EXAMPLES AT N = 25 ===")
    # Suppose baseline passes 6/25 (24%), E1 passes 10/25 (40%), concordant passes = 5
    # a=5, b=1 (base win), c=5 (E1 win), d=14
    example_tables = [
        ("Net +4 tasks: a=5, b=1, c=5, d=14 (P_base=0.24, P_E1=0.40)", 5, 1, 5, 14),
        ("Net +6 tasks: a=5, b=0, c=6, d=14 (P_base=0.20, P_E1=0.44)", 5, 0, 6, 14),
        ("Null difference: a=6, b=2, c=2, d=15 (P_base=0.32, P_E1=0.32)", 6, 2, 2, 15)
    ]
    for desc, a, b, c, d_c in example_tables:
        th, w1, w2, phi, (L, U) = newcombe_paired_ci(a, b, c, d_c)
        p_val = exact_mcnemar_p_value(b, c)
        print(f"Scenario: {desc}")
        print(f"  Theta_hat = {th:+.4f} (E1 - Base)")
        print(f"  E1 Wilson: [{w1[0]:.4f}, {w1[1]:.4f}], Base Wilson: [{w2[0]:.4f}, {w2[1]:.4f}]")
        print(f"  Correlation phi: {phi:.4f}")
        print(f"  Nominal 95% Newcombe Paired Score CI: [{L:+.4f}, {U:+.4f}]")
        print(f"  Exact McNemar two-sided p-value: {p_val:.5f}\n")

if __name__ == '__main__':
    run_scenarios()
