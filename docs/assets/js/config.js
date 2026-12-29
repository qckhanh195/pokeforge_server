// Cấu hình URL backend API cho GitHub Pages.
// Thay DEFAULT_API_BASE bằng URL server thật khi deploy (vd: "https://api.yourdomain.com/api/v1").
// Có thể ghi đè tạm qua query string ?api=https://... hoặc localStorage.setItem("pf_api_base", "...").
const DEFAULT_API_BASE = "http://127.0.0.1:5000/api/v1";

function resolveApiBase() {
  try {
    const params = new URLSearchParams(window.location.search);
    const fromQuery = params.get("api");
    if (fromQuery && /^https?:\/\//i.test(fromQuery)) {
      const cleaned = fromQuery.replace(/\/+$/, "");
      localStorage.setItem("pf_api_base", cleaned);
      return cleaned;
    }
    const fromStorage = localStorage.getItem("pf_api_base");
    if (fromStorage && /^https?:\/\//i.test(fromStorage)) {
      return fromStorage.replace(/\/+$/, "");
    }
  } catch {
    // ignore storage errors
  }
  return DEFAULT_API_BASE;
}

export const API_BASE_URL = resolveApiBase();
export const LOGO_URL = "./assets/images/pokeball-logo.svg";
export const LOGIN_PAGE = "./login.html";
export const DASHBOARD_PAGE = "./dashboard.html";
