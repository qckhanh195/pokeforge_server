import {
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
  reload,
  sendEmailVerification
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

import { auth } from "./firebase-config.js";
import { getApiBase, LOGIN_PAGE } from "./config.js";

function buildFetchError(err, url) {
  if (err && err.name === "TypeError") {
    const isHttpsPage = window.location.protocol === "https:";
    const isHttpApi = /^http:\/\//i.test(url);
    if (isHttpsPage && isHttpApi) {
      const e = new Error(
        `Không thể gọi API HTTP (${url}) từ trang HTTPS (bị trình duyệt chặn Mixed Content). Hãy dùng URL backend HTTPS trong "Cấu hình API Server".`
      );
      e.code = "pf/mixed-content";
      return e;
    }
    const e = new Error(
      `Không kết nối được tới API (${url}). Hãy kiểm tra server đang chạy, bật CORS, hoặc đổi URL trong "Cấu hình API Server".`
    );
    e.code = "pf/network-error";
    return e;
  }
  return err;
}

// Register
export async function register(email, password) {
  const credential = await createUserWithEmailAndPassword(auth, email, password);
  await sendEmailVerification(credential.user);
  return credential.user;
}

// Login
export async function login(email, password) {
  const credential = await signInWithEmailAndPassword(auth, email, password);
  const user = credential.user;

  await reload(user);

  if (!user.emailVerified) {
    const error = new Error(
      "Email chưa được xác minh. Hãy kiểm tra Gmail và xác minh email."
    );
    error.code = "auth/email-not-verified";
    throw error;
  }

  await user.getIdToken(true);
  return await syncAccount(user);
}

// Send verification email
export async function sendVerificationEmail() {
  const user = auth.currentUser;
  if (!user) {
    throw new Error("Không có tài khoản Firebase đang đăng nhập.");
  }
  await sendEmailVerification(user);
  return true;
}

// Sync Firebase account with Flask API
export async function syncAccount(firebaseUser) {
  const token = await firebaseUser.getIdToken(true);
  const apiBase = getApiBase();
  const url = `${apiBase}/auth/sync`;

  let response;
  try {
    response = await fetch(url, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json"
      }
    });
  } catch (err) {
    throw buildFetchError(err, apiBase);
  }

  const result = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(result.message || `Account synchronization failed (${response.status})`);
  }
  return result.data.user;
}

// Get current user
export async function getCurrentUser() {
  const firebaseUser = auth.currentUser;
  if (!firebaseUser) return null;

  await reload(firebaseUser);
  const token = await firebaseUser.getIdToken(true);
  const apiBase = getApiBase();

  let response;
  try {
    response = await fetch(`${apiBase}/auth/me`, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    });
  } catch (err) {
    throw buildFetchError(err, apiBase);
  }

  if (!response.ok) {
    const result = await response.json().catch(() => ({}));
    throw new Error(result.message || "Unable to get current user");
  }

  const result = await response.json();
  return result.data.user;
}

// Logout
export async function logout() {
  const apiBase = getApiBase();
  try {
    await fetch(`${apiBase}/auth/logout`, {
      method: "POST"
    }).catch(() => {});
  } finally {
    await signOut(auth);
  }
  window.location.replace(LOGIN_PAGE);
}

// Listen to authentication changes
export function observeAuth(callback) {
  return onAuthStateChanged(auth, callback);
}
