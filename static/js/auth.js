
import {
    createUserWithEmailAndPassword,
    signInWithEmailAndPassword,
    signOut,
    onAuthStateChanged,
    reload,
    sendEmailVerification
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

import { auth } from "./firebase-config.js";

const API_BASE_URL = "/api/v1";

// Register
export async function register(email, password) {
    const credential = await createUserWithEmailAndPassword(
        auth,
        email,
        password
    );

    // Gửi email xác minh sau khi đăng ký
    await sendEmailVerification(credential.user);

    return credential.user;
}

// Login
export async function login(email, password) {
    const credential = await signInWithEmailAndPassword(
        auth,
        email,
        password
    );

    const user = credential.user;

    // Cập nhật trạng thái email verification mới nhất
    await reload(user);

    if (!user.emailVerified) {
        const error = new Error(
            "Email chưa được xác minh. Hãy kiểm tra Gmail và xác minh email."
        );
        error.code = "auth/email-not-verified";
        throw error;
    }

    // Làm mới Firebase ID Token
    await user.getIdToken(true);

    // Đồng bộ tài khoản với Flask
    return await syncAccount(user);
}

// Send verification email
export async function sendVerificationEmail() {
    try {
        console.log("[AUTH] Starting email verification...");

        const user = auth.currentUser;

        console.log("[AUTH] Current user:", user);

        if (!user) {
            throw new Error("Không có tài khoản Firebase đang đăng nhập.");
        }

        console.log("[AUTH] Email:", user.email);
        console.log("[AUTH] Email verified:", user.emailVerified);

        await sendEmailVerification(user);

        console.log("[AUTH] Verification email sent successfully.");

        return true;

    } catch (error) {
        console.error("[AUTH] Verification error:", error);
        console.error("[AUTH] Error code:", error.code);
        console.error("[AUTH] Error message:", error.message);

        throw error;
    }
}

// Sync Firebase account with Flask
export async function syncAccount(firebaseUser) {
    const token = await firebaseUser.getIdToken(true);

    const response = await fetch(`${API_BASE_URL}/auth/sync`, {
        method: "POST",
        headers: {
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json"
        }
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(
            result.message || "Account synchronization failed"
        );
    }

    return result.data.user;
}

// Get current user
export async function getCurrentUser() {
    const firebaseUser = auth.currentUser;

    if (!firebaseUser) {
        return null;
    }

    await reload(firebaseUser);

    const token = await firebaseUser.getIdToken(true);

    const response = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: {
            "Authorization": `Bearer ${token}`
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
            method: "POST",
            credentials: "same-origin"
        });
    } finally {
        await signOut(auth);
    }

    window.location.replace("/admin/login");
}

// Listen to authentication changes
export function observeAuth(callback) {
    return onAuthStateChanged(auth, callback);
}
