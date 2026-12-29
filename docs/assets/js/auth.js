import {
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
  reload,
  sendEmailVerification
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

import { auth } from "./firebase-config.js";
import { API_BASE_URL, LOGIN_PAGE } from "./config.js";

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

  const response = await fetch(`${API_BASE_URL}/auth/sync`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json"
    }
  });

  const result = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(result.message || "Account synchronization failed");
  }
  return result.data.user;
}

// Get current user
export async function getCurrentUser() {
  const firebaseUser = auth.currentUser;
  if (!firebaseUser) return null;

  await reload(firebaseUser);
  const token = await firebaseUser.getIdToken(true);

  const response = await fetch(`${API_BASE_URL}/auth/me`, {
    headers: {
      Authorization: `Bearer ${token}`
    }
  });

  if (!response.ok) {
    throw new Error("Unable to get current user");
  }

  const result = await response.json();
  return result.data.user;
}

// Logout
export async function logout() {
  try {
    await fetch(`${API_BASE_URL}/auth/logout`, {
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
