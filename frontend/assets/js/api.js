(function () {
  const API_BASE_URL =
    window.SKILLPROOF_API_BASE_URL ||
    localStorage.getItem("skillproof_api_base_url") ||
    "http://localhost:8000/api";

  const DEMO_USER_ID = Number(
    localStorage.getItem("skillproof_user_id") || 1
  );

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

  window.SkillProofAPI = {
    API_BASE_URL,
    DEMO_USER_ID,
    request,

    async getUser(userId) {
      return request(`/users/${userId}`);
    },

    async updateUser(userId, payload) {
      return request(`/users/${userId}`, {
        method: "PUT",
        body: JSON.stringify(payload)
      });
    },

    async getProjects(userId) {
      return request(`/projects/${userId}`);
    },

    async createProject(payload) {
      return request("/projects", {
        method: "POST",
        body: JSON.stringify(payload)
      });
    },

    async getOpportunities() {
      const data = await request("/opportunities");
      return data.opportunities || data.value || data || [];
    },

    async getOpportunity(id) {
      return request(`/opportunities/${id}`);
    },

    async getSkills(userId) {
      const user = await request(`/users/${userId}`);
      return user.skills || [];
    },

    async getDashboard(userId) {
      const [user, projects, opportunities, matches] = await Promise.all([
        request(`/users/${userId}`),
        request(`/projects/${userId}`),
        this.getOpportunities(),
        request(`/matches/user/${userId}`)
      ]);

      return {
        user,
        skills: user.skills || [],
        projects: projects || [],
        opportunities: opportunities || [],
        matches: matches || [],
        project_count: (projects || []).length,
        evidence_count: (user.skills || []).reduce(
          (total, skill) => total + (skill.evidence_count || 0),
          0
        )
      };
    },

    async createMatch(userId, opportunityId) {
      return request(`/matches/${userId}/${opportunityId}`, {
        method: "POST"
      });
    },

    async getMatches(userId) {
      return request(`/matches/user/${userId}`);
    }
  };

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
    if (savedTheme === "dark") {
      document.body.classList.add("dark");
    }

    document.querySelectorAll(".mobile-menu-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const nav = document.getElementById(
          btn.getAttribute("aria-controls")
        );
        if (nav) nav.classList.toggle("open");
      });
    });
  });
})();
