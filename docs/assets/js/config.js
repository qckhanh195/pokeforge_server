// Cấu hình URL backend API cho GitHub Pages.
// Thay DEFAULT_API_BASE bằng URL server HTTPS thật khi deploy (vd: "https://api.yourdomain.com/api/v1").
// Có thể ghi đè tạm qua query string ?api=https://... hoặc ô "Cấu hình API Server" ở trang login.
const DEFAULT_API_BASE = "https://pokeforge-server.onrender.com/api/v1";
const STORAGE_KEY = "pf_api_base";

function normalizeApiUrl(url) {
  return String(url || "").trim().replace(/\/+$/, "");
}

function resolveApiBase() {
  try {
    const params = new URLSearchParams(window.location.search);
    const fromQuery = params.get("api");
    if (fromQuery && /^https?:\/\//i.test(fromQuery)) {
      const cleaned = normalizeApiUrl(fromQuery);
      localStorage.setItem(STORAGE_KEY, cleaned);
      return cleaned;
    }
    const fromStorage = localStorage.getItem(STORAGE_KEY);
    if (fromStorage && /^https?:\/\//i.test(fromStorage)) {
      const cleaned = normalizeApiUrl(fromStorage);
      // Avoid stale HTTP localhost URL breaking HTTPS GitHub Pages
      if (window.location.protocol === "https:" && /^http:\/\//i.test(cleaned)) {
        localStorage.removeItem(STORAGE_KEY);
        return DEFAULT_API_BASE;
      }
      return cleaned;
    }
  } catch {
    // ignore storage errors
  }
  return DEFAULT_API_BASE;
}

export function getApiBase() {
  return resolveApiBase();
}

export function setApiBase(url) {
  const cleaned = normalizeApiUrl(url);
  if (!/^https?:\/\//i.test(cleaned)) {
    throw new Error("URL API phải bắt đầu bằng http:// hoặc https://");
  }
  localStorage.setItem(STORAGE_KEY, cleaned);
  return cleaned;
}

export function resetApiBase() {
  localStorage.removeItem(STORAGE_KEY);
  return DEFAULT_API_BASE;
}

export const API_BASE_URL = resolveApiBase();
export const LOGO_URL = "./assets/images/pokeball-logo.svg";
export const LOGIN_PAGE = "./login.html";
export const DASHBOARD_PAGE = "./dashboard.html";
