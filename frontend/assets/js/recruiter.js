(function () {
  const SHORTLIST_KEY = "skillproof_shortlist";

  function esc(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function skillName(skill) {
    if (typeof skill === "string") return skill;
    return skill?.name || skill?.skill_name || skill?.skill || "";
  }

  function getShortlist() {
    try {
      return JSON.parse(localStorage.getItem(SHORTLIST_KEY) || "[]");
    } catch {
      return [];
    }
  }

  function saveShortlist(items) {
    localStorage.setItem(SHORTLIST_KEY, JSON.stringify(items));
  }

  function isShortlisted(userId, opportunityId) {
    return getShortlist().some(
      x => Number(x.user_id) === Number(userId) &&
           Number(x.opportunity_id) === Number(opportunityId)
    );
  }

  function toggleShortlist(user, opportunity, match) {
    const items = getShortlist();

    const index = items.findIndex(
      x => Number(x.user_id) === Number(user.user_id) &&
           Number(x.opportunity_id) === Number(opportunity.opportunity_id)
    );

    if (index >= 0) {
      items.splice(index, 1);
    } else {
      items.push({
        user_id: user.user_id,
        user_name: user.name,
        opportunity_id: opportunity.opportunity_id,
        opportunity_title: opportunity.title,
        match_score: match?.match_score ?? 0
      });
    }

    saveShortlist(items);
    location.reload();
  }

  async function getUsers() {
    const data = await api.request("/users?role=student");
    return Array.isArray(data) ? data : (data.value || []);
  }

  async function getOpportunities() {
    return await api.getOpportunities();
  }

  function pageShell(title, subtitle, content) {
    return `
      <div class="kicker">Recruiter Workspace</div>
      <h1>${title}</h1>
      <p class="sub">${subtitle}</p>
      ${content}
    `;
  }

  function injectStyles() {
    if (document.getElementById("recruiter-runtime-styles")) return;

    const style = document.createElement("style");
    style.id = "recruiter-runtime-styles";
    style.textContent = `
      .rp-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:24px}
      .rp-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:24px}
      .rp-card h2,.rp-card h3{margin:0 0 10px;font-family:'JetBrains Mono',monospace}
      .rp-card p{color:var(--text-secondary);font-size:12px;line-height:1.6}
      .rp-number{font:800 36px 'JetBrains Mono',monospace;color:var(--blue)}
      .rp-label{margin-top:6px;font:700 9px 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--text-muted)}
      .rp-toolbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:28px 0}
      .rp-select{padding:12px 14px;border:1px solid var(--border);border-radius:10px;background:var(--surface);color:var(--text-primary);font:12px 'JetBrains Mono',monospace}
      .rp-score{font:800 28px 'JetBrains Mono',monospace;color:var(--blue)}
      .rp-skills{display:flex;gap:7px;flex-wrap:wrap;margin-top:14px}
      .rp-skill{padding:6px 8px;border:1px solid var(--border);border-radius:999px;font:700 9px 'JetBrains Mono',monospace}
      .rp-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
      .rp-empty{padding:32px;border:1px dashed var(--border);border-radius:var(--radius);color:var(--text-muted);font:12px 'JetBrains Mono',monospace}
      .rp-error{padding:18px;border:1px solid rgba(220,70,60,.3);border-radius:var(--radius);color:#c44;background:rgba(220,70,60,.05);font:12px 'JetBrains Mono',monospace}
      .rp-muted{color:var(--text-muted);font-size:11px}
      @media(max-width:900px){.rp-grid{grid-template-columns:1fr 1fr}}
      @media(max-width:650px){.rp-grid{grid-template-columns:1fr}}
    `;
    document.head.appendChild(style);
  }

  async function renderDashboard(root) {
    try {
      const [opportunities, users, shortlist] = await Promise.all([
        getOpportunities(),
        getUsers(),
        Promise.resolve(getShortlist())
      ]);

      const jobs = opportunities.slice(0, 6);
      const shortCount = shortlist.length;

      root.innerHTML = pageShell(
        `FIND PEOPLE<br>WHO CAN <span class="accent">PROVE</span><br>THEY CAN DO THE WORK.`,
        "Create jobs, review structured criteria, inspect candidate evidence, and make explainable shortlisting decisions.",
        `
        <section class="section">
          <div class="kicker">Overview</div>
          <h2 class="section-title">YOUR RECRUITING WORKSPACE</h2>
          <div class="rp-grid">
            <div class="rp-card"><div class="rp-number">${jobs.length}</div><div class="rp-label">Active Jobs</div></div>
            <div class="rp-card"><div class="rp-number">${users.length}</div><div class="rp-label">Candidates</div></div>
            <div class="rp-card"><div class="rp-number">${shortCount}</div><div class="rp-label">Shortlisted</div></div>
          </div>
        </section>

        <section class="section">
          <div class="section-head">
            <div>
              <div class="kicker">Jobs</div>
              <h2 class="section-title">ACTIVE JOBS</h2>
            </div>
            <a href="recruiter-jobs.html" class="btn secondary sm">VIEW ALL ?</a>
          </div>

          <div class="rp-grid">
            ${jobs.map(job => `
              <article class="rp-card">
                <div class="job-top">
                  <h3>${esc(job.title)}</h3>
                  <span class="status">ACTIVE</span>
                </div>
                <p>${esc(job.company)}</p>
                <p>${esc(job.description || "")}</p>
                <div class="rp-skills">
                  ${(job.required_skills || []).map(s =>
                    `<span class="rp-skill">${esc(skillName(s))}</span>`
                  ).join("")}
                </div>
                <div class="rp-actions">
                  <a class="btn sm" href="recruiter-candidates.html?job=${encodeURIComponent(job.opportunity_id)}">
                    VIEW CANDIDATES ?
                  </a>
                </div>
              </article>
            `).join("")}
          </div>
        </section>
        `
      );
    } catch (error) {
      root.innerHTML = `<div class="rp-error">Could not load recruiter dashboard: ${esc(error.message)}</div>`;
    }
  }

  async function renderJobs(root) {
    try {
      const opportunities = await getOpportunities();

      root.innerHTML = pageShell(
        `CREATE & MANAGE <span class="accent">JOBS</span>.`,
        "Jobs currently available through the shared SkillProof opportunity contract.",
        `
        <section class="section">
          <div class="kicker">Live Backend Data</div>
          <h2 class="section-title">${opportunities.length} OPPORTUNITIES</h2>

          <div class="rp-grid">
            ${opportunities.map(job => `
              <article class="rp-card">
                <div class="job-top">
                  <h3>${esc(job.title)}</h3>
                  <span class="status">ACTIVE</span>
                </div>
                <p><strong>${esc(job.company)}</strong> · ${esc(job.type)}</p>
                <p>${esc(job.description || "")}</p>
                <div class="rp-skills">
                  ${(job.required_skills || []).map(s =>
                    `<span class="rp-skill">${esc(skillName(s))}</span>`
                  ).join("")}
                </div>
                <div class="rp-actions">
                  <a class="btn sm" href="recruiter-candidates.html?job=${encodeURIComponent(job.opportunity_id)}">
                    FIND CANDIDATES ?
                  </a>
                </div>
              </article>
            `).join("")}
          </div>
        </section>
        `
      );
    } catch (error) {
      root.innerHTML = `<div class="rp-error">Could not load jobs: ${esc(error.message)}</div>`;
    }
  }

  async function renderCandidates(root) {
    try {
      const [opportunities, users] = await Promise.all([
        getOpportunities(),
        getUsers()
      ]);

      const params = new URLSearchParams(location.search);
      const selectedId = Number(params.get("job")) || opportunities[0]?.opportunity_id;

      root.innerHTML = pageShell(
        `FIND <span class="accent">PROVABLE</span> TALENT.`,
        "Candidates are ranked using the real backend match calculation for the selected opportunity.",
        `
        <section class="section">
          <div class="rp-toolbar">
            <label class="rp-muted">JOB</label>
            <select id="recruiter-job-select" class="rp-select">
              ${opportunities.map(o => `
                <option value="${o.opportunity_id}" ${Number(o.opportunity_id) === selectedId ? "selected" : ""}>
                  ${esc(o.title)} — ${esc(o.company)}
                </option>
              `).join("")}
            </select>
          </div>

          <div id="candidate-results" class="rp-grid">
            <div class="rp-empty">Calculating candidate matches...</div>
          </div>
        </section>
        `
      );

      const select = document.getElementById("recruiter-job-select");
      select.addEventListener("change", () => {
        location.href = `recruiter-candidates.html?job=${encodeURIComponent(select.value)}`;
      });

      const opportunity = opportunities.find(
        o => Number(o.opportunity_id) === selectedId
      );

      if (!opportunity) {
        document.getElementById("candidate-results").innerHTML =
          `<div class="rp-empty">No opportunity selected.</div>`;
        return;
      }

      const results = await Promise.all(
        users.map(async user => {
          try {
            const match = await api.createMatch(
              user.user_id,
              opportunity.opportunity_id
            );
            return { user, match };
          } catch {
            return {
              user,
              match: {
                match_score: 0,
                strengths: [],
                gaps: []
              }
            };
          }
        })
      );

      results.sort(
        (a, b) => (b.match.match_score || 0) - (a.match.match_score || 0)
      );

      document.getElementById("candidate-results").innerHTML = results.map(
        ({ user, match }) => `
          <article class="rp-card">
            <div class="job-top">
              <div>
                <h3>${esc(user.name)}</h3>
                <p>${esc(user.email)}</p>
              </div>
              <div class="rp-score">${Number(match.match_score || 0)}%</div>
            </div>

            <p>${esc(user.education || "Education not provided")}</p>

            <div class="rp-skills">
              ${(user.skills || []).map(s =>
                `<span class="rp-skill">${esc(skillName(s))} · ${Number(s.score || 0)}</span>`
              ).join("") || `<span class="rp-muted">No verified skill evidence yet</span>`}
            </div>

            <div class="rp-actions">
              <button
                class="btn sm shortlist-btn"
                data-user="${user.user_id}"
                data-job="${opportunity.opportunity_id}">
                ${isShortlisted(user.user_id, opportunity.opportunity_id)
                  ? "REMOVE FROM SHORTLIST"
                  : "SHORTLIST CANDIDATE"}
              </button>
            </div>
          </article>
        `
      ).join("");

      document.querySelectorAll(".shortlist-btn").forEach(button => {
        button.addEventListener("click", () => {
          const user = users.find(
            u => Number(u.user_id) === Number(button.dataset.user)
          );
          toggleShortlist(user, opportunity, results.find(
            r => Number(r.user.user_id) === Number(button.dataset.user)
          )?.match);
        });
      });
    } catch (error) {
      root.innerHTML = `<div class="rp-error">Could not load candidates: ${esc(error.message)}</div>`;
    }
  }

  async function renderShortlist(root) {
    try {
      const shortlist = getShortlist();

      root.innerHTML = pageShell(
        `YOUR <span class="accent">SHORTLIST</span>.`,
        "Candidates selected by the recruiter from real backend match results.",
        `
        <section class="section">
          <div class="kicker">Saved Candidates</div>
          <h2 class="section-title">${shortlist.length} SHORTLISTED</h2>

          <div class="rp-grid">
            ${
              shortlist.length
                ? shortlist.map(item => `
                  <article class="rp-card">
                    <div class="job-top">
                      <h3>${esc(item.user_name)}</h3>
                      <div class="rp-score">${Number(item.match_score || 0)}%</div>
                    </div>
                    <p>${esc(item.opportunity_title)}</p>
                    <div class="rp-actions">
                      <a class="btn secondary sm"
                         href="recruiter-candidates.html?job=${encodeURIComponent(item.opportunity_id)}">
                        VIEW CANDIDATES
                      </a>
                      <button class="btn sm remove-shortlist"
                              data-user="${item.user_id}"
                              data-job="${item.opportunity_id}">
                        REMOVE
                      </button>
                    </div>
                  </article>
                `).join("")
                : `<div class="rp-empty">No candidates shortlisted yet. Open Candidates and select a job.</div>`
            }
          </div>
        </section>
        `
      );

      document.querySelectorAll(".remove-shortlist").forEach(button => {
        button.addEventListener("click", () => {
          const items = getShortlist().filter(
            x => !(Number(x.user_id) === Number(button.dataset.user) &&
                   Number(x.opportunity_id) === Number(button.dataset.job))
          );
          saveShortlist(items);
          renderShortlist(root);
        });
      });
    } catch (error) {
      root.innerHTML = `<div class="rp-error">Could not load shortlist: ${esc(error.message)}</div>`;
    }
  }

  async function init() {
    const root = document.querySelector("main.page");
    if (!root || !window.api) return;

    injectStyles();

    const page = location.pathname.split("/").pop();

    if (page === "recruiter-dashboard.html") {
      await renderDashboard(root);
    } else if (page === "recruiter-jobs.html") {
      await renderJobs(root);
    } else if (page === "recruiter-candidates.html") {
      await renderCandidates(root);
    } else if (page === "recruiter-shortlist.html") {
      await renderShortlist(root);
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
