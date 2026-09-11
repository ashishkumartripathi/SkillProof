
(function () {
  const API_BASE_URL =
    window.SKILLPROOF_API_BASE_URL ||
    localStorage.getItem("skillproof_api_base_url") ||
    "http://localhost:8000/api";

  const DEMO_USER_ID = Number(
    localStorage.getItem("skillproof_user_id") || 1
  );

  const demoUser = {
    user_id: DEMO_USER_ID,
    name: "Rushil Mahajan",
    email: "student@skillproof.local",
    role: "student",
    headline: "Computer Science Student"
  };

  const demoSkills = [
    { skill_id: 1, name: "React", score: 91, confidence: "HIGH", evidence_count: 3 },
    { skill_id: 2, name: "JavaScript", score: 87, confidence: "HIGH", evidence_count: 3 },
    { skill_id: 3, name: "Node.js", score: 79, confidence: "HIGH", evidence_count: 2 },
    { skill_id: 4, name: "PostgreSQL", score: 72, confidence: "HIGH", evidence_count: 2 },
    { skill_id: 5, name: "Docker", score: 61, confidence: "MEDIUM", evidence_count: 1 },
    { skill_id: 6, name: "REST API", score: 76, confidence: "HIGH", evidence_count: 2 }
  ];

  const demoOpportunities = [
    {
      opportunity_id: 1,
      title: "Frontend Developer Intern",
      company: "Product Studio",
      description: "React, JavaScript, REST APIs and modern frontend development.",
      match_score: 87,
      required_skills: ["React", "JavaScript", "REST API"],
      gap_skills: ["TypeScript"]
    },
    {
      opportunity_id: 2,
      title: "Full Stack Intern",
      company: "Build Labs",
      description: "Build APIs and web applications using JavaScript and Node.js.",
      match_score: 81,
      required_skills: ["JavaScript", "Node.js", "REST API"],
      gap_skills: []
    },
    {
      opportunity_id: 3,
      title: "Backend Developer Intern",
      company: "DataWorks",
      description: "Backend services, PostgreSQL and containerized applications.",
      match_score: 76,
      required_skills: ["Node.js", "PostgreSQL", "Docker"],
      gap_skills: []
    }
  ];

  const demoProjects = [
    {
      project_id: 1,
      title: "E-Commerce Platform",
      description: "Full-stack e-commerce platform with authentication, product management and an admin dashboard.",
      repository_url: "https://github.com/example/ecommerce",
      skills: ["React", "Node.js", "PostgreSQL", "Docker", "REST API"],
      evidence: [
        { evidence_id: "evidence_087", type: "PROJECT", status: "VERIFIED" },
        { evidence_id: "evidence_104", type: "REPOSITORY", status: "PENDING" }
      ]
    }
  ];

  const demoMatches = demoOpportunities.map((o, i) => ({
    match_id: 100 + i,
    job_id: o.opportunity_id,
    candidate_id: DEMO_USER_ID,
    overall_score: o.match_score,
    recommendation: o.match_score >= 85 ? "STRONG_MATCH" : "GOOD_MATCH",
    criterion_scores: o.required_skills.map((name, n) => ({
      criterion_id: n + 1,
      criterion_name: name,
      importance: n === 0 ? 1 : 0.8,
      candidate_score: Math.max(55, o.match_score - n * 4),
      evidence_references: [],
      explanation: "Structured candidate evidence supports this criterion."
    })),
    strengths: ["Relevant project evidence", "Multiple demonstrated technologies"],
    gaps: o.gap_skills,
    evidence_references: [],
    verification_summary: {
      verified: 4,
      partially_verified: 1,
      pending: 1,
      unverified: 0,
      conflict: 0,
      not_checked: 0
    },
    confidence: "HIGH",
    reasoning_summary: "Strong fit based on demonstrated project and skill evidence.",
    generated_at: new Date().toISOString(),
    model_version: "demo-fallback-v1"
  }));

  async function request(path, options = {}) {
    const response = await fetch(API_BASE_URL + path, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {})
      }
    });
    if (!response.ok) {
      const error = new Error("API request failed");
      error.status = response.status;
      throw error;
    }
    return response.json();
  }

  async function safeRequest(path, fallback) {
    try {
      return await request(path);
    } catch (error) {
      console.info("[SkillProof] Using demo fallback for", path);
      return fallback;
    }
  }

  window.SkillProofAPI = {
    API_BASE_URL,
    DEMO_USER_ID,
    request,
    async getUser(userId) {
      return safeRequest(`/users/${userId}`, demoUser);
    },
    async updateUser(userId, payload) {
      try { return await request(`/users/${userId}`, { method: "PUT", body: JSON.stringify(payload) }); }
      catch (_) { return { ...demoUser, ...payload, user_id: userId }; }
    },
    async getProjects(userId) {
      return safeRequest(`/projects/${userId}`, demoProjects);
    },
    async createProject(payload) {
      try { return await request("/projects", { method: "POST", body: JSON.stringify(payload) }); }
      catch (_) { return { project_id: Date.now(), ...payload }; }
    },
    async getOpportunities() {
      return safeRequest("/opportunities", demoOpportunities);
    },
    async getOpportunity(id) {
      const fallback = demoOpportunities.find(x => String(x.opportunity_id) === String(id)) || demoOpportunities[0];
      return safeRequest(`/opportunities/${id}`, fallback);
    },
    async getSkills(userId) {
      return demoSkills;
    },
    async getDashboard(userId) {
      return {
        user: demoUser,
        skills: demoSkills,
        project_count: demoProjects.length,
        evidence_count: demoSkills.reduce((n, s) => n + s.evidence_count, 0),
        matches: demoMatches,
        gaps: ["TypeScript"],
        next_action: {
          title: "Add stronger evidence for TypeScript",
          description: "Connect a project or repository that demonstrates TypeScript usage."
        }
      };
    },
    async createMatch(userId, opportunityId) {
      return demoMatches.find(m => String(m.job_id) === String(opportunityId)) || demoMatches[0];
    }
  };

  // Preserve the legacy global name used by the existing prototype pages.
  window.api = window.SkillProofAPI;
  window.DEMO_USER_ID = DEMO_USER_ID;

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-theme-toggle]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.body.classList.toggle("dark");
        localStorage.setItem(
          "skillproof_theme",
          document.body.classList.contains("dark") ? "dark" : "light"
        );
      });
    });

    const savedTheme = localStorage.getItem("skillproof_theme");
    if (savedTheme === "dark") document.body.classList.add("dark");

    document.querySelectorAll(".mobile-menu-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const nav = document.getElementById(btn.getAttribute("aria-controls"));
        if (nav) nav.classList.toggle("open");
      });
    });
  });
})();
