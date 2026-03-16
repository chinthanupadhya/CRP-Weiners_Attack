"""
wieners.py — Pure Python implementation of Wiener's RSA Attack
No external APIs. No paid services. Just math.
"""

import math


# ─────────────────────────────────────────────────────────────
# STEP 1 — Continued Fraction Expansion
# ─────────────────────────────────────────────────────────────

def continued_fraction(numerator, denominator):
    """
    Express numerator/denominator as a continued fraction.
    Returns the list of partial quotients [a0, a1, a2, ...].

    Algorithm:
        Repeatedly take the integer part, then flip the remainder.
        e.g. 17/3233 → [0, 190, 5, 1, ...]
    """
    quotients = []
    steps = []  # for UI explanation

    a = numerator
    b = denominator

    while b != 0:
        q = a // b          # integer part
        r = a % b           # remainder
        quotients.append(q)
        steps.append({
            "a": a,
            "b": b,
            "quotient": q,
            "remainder": r,
            "expression": f"{a} ÷ {b} = {q} remainder {r}"
        })
        a = b
        b = r

    return quotients, steps


# ─────────────────────────────────────────────────────────────
# STEP 2 — Build Convergents from Partial Quotients
# ─────────────────────────────────────────────────────────────

def build_convergents(quotients):
    """
    Build convergents h_i/k_i of e/n.

    Each convergent h/k satisfies h/k ≈ e/n.
    In Wiener's attack: h plays the role of 'k' (secret integer),
    and k plays the role of 'd' (private key candidate).

    Recurrence:
        h(i) = a(i) * h(i-1) + h(i-2)    starting: h(-1)=1, h(0)=a0
        k(i) = a(i) * k(i-1) + k(i-2)    starting: k(-1)=0, k(0)=1
    """
    convergents = []

    h_prev2, h_prev1 = 1, quotients[0] if quotients else 0   # h(-1), h(0)
    k_prev2, k_prev1 = 0, 1                                   # k(-1), k(0)

    # First convergent
    if quotients:
        convergents.append({
            "index": 0,
            "a": quotients[0],
            "k": h_prev1,   # numerator  (plays role of secret k in Wiener)
            "d": k_prev1,   # denominator (candidate for private key d)
            "fraction": f"{h_prev1}/{k_prev1}",
            "formula_k": f"{quotients[0]}",
            "formula_d": "1",
        })

    for i in range(1, len(quotients)):
        a = quotients[i]
        h = a * h_prev1 + h_prev2
        k = a * k_prev1 + k_prev2

        convergents.append({
            "index": i,
            "a": a,
            "k": h,   # numerator  (plays role of secret k)
            "d": k,   # denominator (candidate for private key d)
            "fraction": f"{h}/{k}",
            "formula_k": f"{a}×{h_prev1} + {h_prev2} = {h}",
            "formula_d": f"{a}×{k_prev1} + {k_prev2} = {k}",
        })

        h_prev2, h_prev1 = h_prev1, h
        k_prev2, k_prev1 = k_prev1, k

    return convergents


# ─────────────────────────────────────────────────────────────
# STEP 3 — Test Each Convergent (5 Filters)
# ─────────────────────────────────────────────────────────────

def is_perfect_square(n):
    """Return (True, root) if n is a perfect square, else (False, None)."""
    if n < 0:
        return False, None
    root = int(math.isqrt(n))
    if root * root == n:
        return True, root
    return False, None


def test_convergent(n, e, k, d):
    """
    Run all 5 filters on a candidate convergent k/d.
    Returns a dict with pass/fail for each filter and the result if found.
    """
    result = {
        "k": k, "d": d,
        "filter1": None, "filter2": None,
        "filter3": None, "filter4": None, "filter5": None,
        "phi_n": None, "discriminant": None, "sqrt_disc": None,
        "p": None, "q": None,
        "success": False,
        "fail_at": None,
    }

    # Filter 1: k must be > 0
    if k <= 0:
        result["filter1"] = False
        result["fail_at"] = 1
        result["fail_reason"] = "k = 0, skip (division by zero)"
        return result
    result["filter1"] = True

    # Filter 2: d must be odd
    if d % 2 == 0:
        result["filter2"] = False
        result["fail_at"] = 2
        result["fail_reason"] = f"d = {d} is even, skip"
        return result
    result["filter2"] = True

    # Filter 3: (e*d - 1) must be divisible by k → gives integer φ(n)
    numerator = e * d - 1
    if numerator % k != 0:
        result["filter3"] = False
        result["fail_at"] = 3
        result["fail_reason"] = f"(e×d − 1) / k = {numerator}/{k} is not a whole number"
        return result

    phi_n = numerator // k
    result["filter3"] = True
    result["phi_n"] = phi_n

    # Filter 4: discriminant of x² - (n - φ(n) + 1)x + n must be a perfect square
    # p + q = n - φ(n) + 1,  p * q = n
    sum_pq = n - phi_n + 1
    discriminant = sum_pq * sum_pq - 4 * n
    result["discriminant"] = discriminant

    is_sq, sqrt_disc = is_perfect_square(discriminant)
    result["sqrt_disc"] = sqrt_disc

    if not is_sq:
        result["filter4"] = False
        result["fail_at"] = 4
        result["fail_reason"] = f"Discriminant {discriminant} is not a perfect square"
        return result
    result["filter4"] = True

    # Filter 5: roots p and q must be integers and p*q must equal n
    if (sum_pq + sqrt_disc) % 2 != 0:
        result["filter5"] = False
        result["fail_at"] = 5
        result["fail_reason"] = "Roots are not integers"
        return result

    p = (sum_pq + sqrt_disc) // 2
    q = (sum_pq - sqrt_disc) // 2

    if p * q != n:
        result["filter5"] = False
        result["fail_at"] = 5
        result["fail_reason"] = f"p×q = {p}×{q} = {p*q} ≠ n = {n}"
        return result

    result["filter5"] = True
    result["p"] = p
    result["q"] = q
    result["success"] = True

    return result


# ─────────────────────────────────────────────────────────────
# MAIN ATTACK FUNCTION
# ─────────────────────────────────────────────────────────────

def wieners_attack(n, e, ciphertext=None):
    """
    Full Wiener's Attack on RSA public key (n, e).
    Returns a complete step-by-step breakdown for the UI.
    """
    output = {
        "n": n,
        "e": e,
        "ciphertext": ciphertext,
        "wiener_condition": None,
        "wiener_bound": None,
        "vulnerable": None,
        "e_over_n": e / n,
        "cf_quotients": [],
        "cf_steps": [],
        "convergents": [],
        "tests": [],
        "success": False,
        "d": None,
        "p": None,
        "q": None,
        "phi_n": None,
        "plaintext": None,
        "error": None,
    }

    # ── Wiener's condition check ──────────────────────────────
    bound = (n ** 0.25) / 3
    output["wiener_bound"] = round(bound, 4)

    # Step 1: Continued fraction expansion of e/n
    quotients, cf_steps = continued_fraction(e, n)
    output["cf_quotients"] = quotients
    output["cf_steps"] = cf_steps

    # Step 2: Build convergents
    convergents = build_convergents(quotients)
    output["convergents"] = convergents

    # Step 3: Test each convergent
    for conv in convergents:
        k = conv["k"]
        d = conv["d"]

        test = test_convergent(n, e, k, d)
        test["convergent_index"] = conv["index"]
        test["fraction"] = conv["fraction"]
        output["tests"].append(test)

        if test["success"]:
            output["success"] = True
            output["d"] = d
            output["p"] = test["p"]
            output["q"] = test["q"]
            output["phi_n"] = test["phi_n"]
            output["vulnerable"] = True

            # Verify Wiener's condition
            output["wiener_condition"] = d < bound

            # Decrypt if ciphertext provided
            if ciphertext is not None:
                try:
                    plaintext_int = pow(ciphertext, d, n)
                    output["plaintext_int"] = plaintext_int
                    # Try to decode as text
                    try:
                        byte_length = (plaintext_int.bit_length() + 7) // 8
                        plaintext_bytes = plaintext_int.to_bytes(byte_length, byteorder='big')
                        output["plaintext"] = plaintext_bytes.decode('utf-8', errors='replace')
                    except Exception:
                        output["plaintext"] = str(plaintext_int)
                except Exception as ex:
                    output["error"] = f"Decryption error: {str(ex)}"
            break

    if not output["success"]:
        output["vulnerable"] = False
        output["wiener_condition"] = False

    return output


# ─────────────────────────────────────────────────────────────
# HELPER — Modular Inverse (for key verification display)
# ─────────────────────────────────────────────────────────────

def mod_inverse(a, m):
    """Extended Euclidean Algorithm to find modular inverse."""
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        return None
    return x % m


def extended_gcd(a, b):
    if a == 0:
        return b, 0, 1
    g, x, y = extended_gcd(b % a, a)
    return g, y - (b // a) * x, x


# ─────────────────────────────────────────────────────────────
# ENCRYPT HELPER (for demo / testing)
# ─────────────────────────────────────────────────────────────

def encrypt_message(message, e, n):
    """
    Encrypt a string message using RSA public key (e, n).
    Returns ciphertext as integer.
    """
    message_int = int.from_bytes(message.encode('utf-8'), byteorder='big')
    if message_int >= n:
        raise ValueError("Message too long for this key size")
    return pow(message_int, e, n)
