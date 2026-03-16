# Wiener's RSA Attack — Web Tool

A self-contained Flask web application that demonstrates Wiener's RSA attack
with a full step-by-step visual breakdown.

**No API keys. No external services. Pure Python math.**

---

## Setup (takes 2 minutes)

### 1. Install dependencies

```bash
pip install flask
```

That's the only dependency.

### 2. Run the server

```bash
cd wieners_app
python app.py
```

### 3. Open your browser

```
http://localhost:5000
```

---

## Project Structure

```
wieners_app/
│
├── app.py              ← Flask server (routes)
├── wieners.py          ← Pure Python Wiener's algorithm
│
├── templates/
│   └── index.html      ← Frontend HTML
│
└── static/
    ├── css/style.css   ← Styling
    └── js/main.js      ← Frontend logic
```

---

## How to Use

1. Enter a public key `(n, e)` — or click a **demo button**
2. Optionally enter a ciphertext integer to decrypt
3. Use the **Encrypt helper** to generate a test ciphertext
4. Click **Run Wiener's Attack**
5. View results across three tabs:
   - **Continued Fraction** — partial quotients and steps
   - **Convergents** — the k/d candidate list
   - **Filter Tests** — which candidate passed all 5 filters

---

## Test Keys

| n | e | d | Vulnerable? |
|---|---|---|-------------|
| 90581 | 17993 | 5 | Yes |
| 17081 | 4781 | 7 | Yes |
| 3233 | 17 | 2753 | No (d too large for n) |

---

## Algorithm Reference

1. Compute `e/n`
2. Expand as continued fraction `[a₀; a₁, a₂, ...]`
3. Build convergents `k₀/d₀, k₁/d₁, ...`
4. For each candidate `k/d`, run 5 filters:
   - k > 0
   - d is odd
   - `φ(n) = (e×d − 1)/k` is a whole integer
   - Discriminant of `x² − (n−φ(n)+1)x + n` is a perfect square
   - Roots `p, q` satisfy `p×q = n`
5. Decrypt: `m = c^d mod n`
