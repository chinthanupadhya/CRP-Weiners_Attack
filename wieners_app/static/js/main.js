/* main.js — Wiener's RSA Attack Tool Frontend */
 
const DEMOS = {
  small:  { n: "90581",   e: "17993" },
  medium: { n: "17081",   e: "4781"  },
  secure: { n: "3233",    e: "17"    }
};
 
function loadDemo(key) {
  const demo = DEMOS[key];
  document.getElementById("input-n").value  = demo.n;
  document.getElementById("input-e").value  = demo.e;
  document.getElementById("input-ct").value = "";
}
 
async function encryptDemo() {
  const msg = document.getElementById("enc-msg").value.trim();
  const n   = document.getElementById("input-n").value.trim();
  const e   = document.getElementById("input-e").value.trim();
  const out = document.getElementById("enc-result");
 
  if (!msg || !n || !e) { alert("Fill in n, e, and a message first."); return; }
 
  out.textContent = "Encrypting...";
  out.classList.remove("hidden");
 
  try {
    const res  = await fetch("/encrypt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg, n, e }),
    });
    const data = await res.json();
    if (data.error) {
      out.textContent = "Error: " + data.error;
      out.style.color = "var(--red)";
    } else {
      const ct = String(data.ciphertext);
      out.textContent = "Ciphertext copied to field!";
      out.style.color = "var(--green)";
      document.getElementById("input-ct").value = ct;
    }
  } catch (err) {
    out.textContent = "Error: " + err.message;
    out.style.color = "var(--red)";
  }
}
 
document.getElementById("attack-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
 
  const runBtn  = document.getElementById("run-btn");
  const n  = document.getElementById("input-n").value.trim();
  const e  = document.getElementById("input-e").value.trim();
  const ct = document.getElementById("input-ct").value.trim();
 
  if (!n || !e) { showError("Please enter both n and e."); return; }
 
  runBtn.disabled = true;
  runBtn.textContent = "Analysing...";
 
  try {
    const res  = await fetch("/attack", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ n, e, ciphertext: ct }),
    });
 
    if (!res.ok) {
      const err = await res.json();
      showError(err.error || "Server error.");
      return;
    }
 
    const data = await res.json();
    if (data.error) { showError(data.error); return; }
    renderResults(data);
 
  } catch (err) {
    showError("Could not connect. Is Flask running? Error: " + err.message);
  } finally {
    runBtn.disabled  = false;
    runBtn.textContent = "Run Wiener's Attack";
  }
});
 
function showError(msg) {
  document.getElementById("results-body").innerHTML =
    `<div class="error-box">⚠  ${msg}</div>`;
}
 
function renderResults(data) {
  const body = document.getElementById("results-body");
  body.innerHTML = "";
 
  // ── Verdict ──────────────────────────────────────────────────
  const verdictDiv = document.createElement("div");
  verdictDiv.className = "verdict-banner";
  verdictDiv.dataset.verdict = data.success ? "success" : "fail";
 
  if (data.success) {
    verdictDiv.innerHTML = `
      <div class="verdict-icon">🔓</div>
      <div class="verdict-text">
        <div class="verdict-title" style="color:var(--green)">Key Compromised — Wiener's Attack Succeeded</div>
        <div class="verdict-sub">Private key d = ${data.d} recovered from public key alone.</div>
      </div>`;
  } else {
    verdictDiv.innerHTML = `
      <div class="verdict-icon">🔒</div>
      <div class="verdict-text">
        <div class="verdict-title">Attack Failed — Key Appears Secure</div>
        <div class="verdict-sub">No convergent passed all five filters. d is likely large.</div>
      </div>`;
  }
  body.appendChild(verdictDiv);
 
  // ── Facts grid ───────────────────────────────────────────────
  const facts = [
    { label: "Wiener Bound (n¼/3)", value: data.wiener_bound ?? "—" },
    { label: "e / n",               value: data.e_over_n ? data.e_over_n.toFixed(8) : "—" },
    { label: "Private Key d",       value: data.success ? data.d : "Not found", highlight: data.success },
    { label: "φ(n)",                value: data.phi_n ?? "—" },
    { label: "Prime p",             value: data.p ?? "—" },
    { label: "Prime q",             value: data.q ?? "—" },
  ];
  const grid = document.createElement("div");
  grid.className = "facts-grid";
  facts.forEach(f => {
    const card = document.createElement("div");
    card.className = "fact-card" + (f.highlight ? " highlight" : "");
    card.innerHTML = `<div class="fact-label">${f.label}</div>
                      <div class="fact-value">${f.value}</div>`;
    grid.appendChild(card);
  });
  body.appendChild(grid);
 
  // ── Plaintext ────────────────────────────────────────────────
  if (data.plaintext) {
    const ptBox = document.createElement("div");
    ptBox.className = "plaintext-box";
    ptBox.innerHTML = `<div class="plaintext-label">Decrypted Plaintext</div>
                       <div class="plaintext-value mono">"${data.plaintext}"</div>`;
    body.appendChild(ptBox);
  }
 
  // ── Tabs ─────────────────────────────────────────────────────
  const tabBar = document.createElement("div");
  tabBar.className = "tabs";
  const tabContents = {};
 
  [["cf","Continued Fraction"], ["convergents","Convergents"], ["tests","Filter Tests"]].forEach(([id, label]) => {
    const btn = document.createElement("button");
    btn.className = "tab-btn" + (id === "cf" ? " active" : "");
    btn.textContent = label;
    btn.onclick = () => {
      tabBar.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      Object.values(tabContents).forEach(c => c.classList.remove("active"));
      tabContents[id].classList.add("active");
    };
    tabBar.appendChild(btn);
 
    const content = document.createElement("div");
    content.className = "tab-content" + (id === "cf" ? " active" : "");
    tabContents[id] = content;
  });
  body.appendChild(tabBar);
  Object.values(tabContents).forEach(c => body.appendChild(c));
 
  // ── Tab: Continued Fraction ───────────────────────────────
  const cfTab = tabContents["cf"];
  const quotients = data.cf_quotients || [];
  cfTab.innerHTML = `
    <p class="tab-intro">Expressing e/n as a continued fraction [a₀; a₁, a₂, ...]. Each step: take integer part → flip remainder → repeat.</p>
    <div class="cf-quotients">e/n = [${quotients[0]}; ${quotients.slice(1).join(", ")}]</div>
    <table class="data-table">
      <thead><tr><th>#</th><th>Expression</th><th>Quotient aᵢ</th><th>Remainder</th></tr></thead>
      <tbody>${(data.cf_steps||[]).map((s,i) =>
        `<tr><td>${i}</td><td>${s.a} ÷ ${s.b}</td>
         <td style="color:var(--gold)">${s.quotient}</td>
         <td>${s.remainder}</td></tr>`).join("")}
      </tbody>
    </table>`;
 
  // ── Tab: Convergents ──────────────────────────────────────
  const convTab = tabContents["convergents"];
  convTab.innerHTML = `
    <p class="tab-intro">Each convergent kᵢ/dᵢ gets closer to e/n. One denominator is the private key d.</p>
    <div class="formula-block">k(i) = a(i) × k(i-1) + k(i-2) &nbsp;|&nbsp; d(i) = a(i) × d(i-1) + d(i-2)</div>
    <table class="data-table">
      <thead><tr><th>Cᵢ</th><th>aᵢ</th><th>k</th><th>d (candidate)</th><th>Fraction</th></tr></thead>
      <tbody>${(data.convergents||[]).map(c => {
        const win = data.success && c.d === data.d;
        return `<tr class="${win ? 'row-success' : ''}">
          <td>C${c.index}</td><td>${c.a}</td>
          <td>${c.k}</td>
          <td style="color:${win?'var(--green)':'inherit'};font-weight:${win?'700':'400'}">${c.d}${win?' ← d':''}</td>
          <td>${c.fraction}</td></tr>`;
      }).join("")}
      </tbody>
    </table>`;
 
  // ── Tab: Filter Tests ─────────────────────────────────────
  const testsTab = tabContents["tests"];
  testsTab.innerHTML = `<p class="tab-intro">Each candidate d is tested through 5 filters. First to pass all 5 is the private key.</p>`;
 
  const filterNames = [
    "k > 0",
    "d is odd",
    "φ(n) = (e×d − 1)/k is a whole integer",
    "Discriminant is a perfect square",
    "p × q = n"
  ];
 
  (data.tests||[]).forEach(test => {
    const card = document.createElement("div");
    card.className = "test-card " + (test.success ? "success" : "fail");
 
    const badge = test.success
      ? `<span class="test-badge badge-success">✓ PASSED</span>`
      : test.fail_at === 1
      ? `<span class="test-badge badge-skip">SKIPPED</span>`
      : `<span class="test-badge badge-fail">✗ Failed at filter ${test.fail_at}</span>`;
 
    card.innerHTML = `
      <div class="test-card-header">
        <span class="test-fraction">k=${test.k} / d=${test.d}</span>
        ${badge}
      </div>
      <div class="test-card-body">
        <div class="test-filters">
          ${filterNames.map((name, fi) => {
            const fn = fi + 1;
            let cls = "", icon = "○", detail = "Not reached";
            if (test.success || fn < (test.fail_at ?? 99)) {
              cls = "pass"; icon = "✓";
              if (fn === 3) detail = `φ(n) = ${test.phi_n}`;
              else if (fn === 4) detail = `discriminant = ${test.discriminant}, √ = ${test.sqrt_disc}`;
              else if (fn === 5) detail = `p=${test.p}, q=${test.q}, p×q=${test.p*test.q}`;
              else detail = "Passed";
            } else if (fn === test.fail_at) {
              cls = "fail"; icon = "✗"; detail = test.fail_reason || "Failed";
            }
            return `<div class="filter-row ${cls}">
              <span class="filter-icon">${icon}</span>
              <span class="filter-text">Filter ${fn}: ${name} — ${detail}</span>
            </div>`;
          }).join("")}
        </div>
      </div>`;
    testsTab.appendChild(card);
  });
 
  document.getElementById("results-panel").scrollIntoView({ behavior: "smooth" });
}