/**
 * JWT token storage strategy:
 * - Access token is kept strictly in memory (module scope) to minimize XSS exposure.
 * - Refresh token is stored in sessionStorage (tab-scoped, cleared when the tab closes)
 *   so page reloads can silently obtain a fresh access token without persisting long-lived
 *   tokens in localStorage.
 */

const REFRESH_TOKEN_KEY = "autoscaler_refresh_token";

let inMemoryAccessToken = null;

export function getAccessToken() {
  return inMemoryAccessToken;
}

export function setAccessToken(token) {
  inMemoryAccessToken = token || null;
}

export function getRefreshToken() {
  try {
    return sessionStorage.getItem(REFRESH_TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setRefreshToken(token) {
  try {
    if (token) {
      sessionStorage.setItem(REFRESH_TOKEN_KEY, token);
    } else {
      sessionStorage.removeItem(REFRESH_TOKEN_KEY);
    }
  } catch {
    // Ignore storage access errors in restricted environments
  }
}

export function setTokens({ access, refresh }) {
  if (access !== undefined) {
    setAccessToken(access);
  }
  if (refresh !== undefined) {
    setRefreshToken(refresh);
  }
}

export function clearTokens() {
  inMemoryAccessToken = null;
  setRefreshToken(null);
}
