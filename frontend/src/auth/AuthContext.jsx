import { createContext, useCallback, useEffect, useMemo, useState } from "react";
import { setUnauthorizedHandler } from "../api/axiosClient";
import { authService } from "../services/authService";
import { clearTokens, getRefreshToken, setTokens } from "./tokenStorage";

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isInitializing, setIsInitializing] = useState(true);

  const handleForceLogout = useCallback(() => {
    clearTokens();
    setUser(null);
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(handleForceLogout);
    return () => setUnauthorizedHandler(null);
  }, [handleForceLogout]);

  useEffect(() => {
    let isMounted = true;

    async function bootstrapSession() {
      const refresh = getRefreshToken();
      if (!refresh) {
        if (isMounted) setIsInitializing(false);
        return;
      }

      try {
        const refreshed = await authService.refreshToken(refresh);
        setTokens({
          access: refreshed.access,
          refresh: refreshed.refresh ?? refresh,
        });
        const profile = await authService.getProfile();
        if (isMounted) {
          setUser(profile);
        }
      } catch {
        clearTokens();
        if (isMounted) {
          setUser(null);
        }
      } finally {
        if (isMounted) {
          setIsInitializing(false);
        }
      }
    }

    bootstrapSession();
    return () => {
      isMounted = false;
    };
  }, []);

  const login = useCallback(async (credentials) => {
    const data = await authService.login(credentials);
    setTokens({ access: data.access, refresh: data.refresh });
    setUser(data.user);
    return data.user;
  }, []);

  const register = useCallback(async (payload) => {
    return authService.register(payload);
  }, []);

  const logout = useCallback(async () => {
    const refresh = getRefreshToken();
    try {
      if (refresh) {
        await authService.logout(refresh);
      }
    } catch {
      // Clear local session even if token was already expired/blacklisted
    } finally {
      clearTokens();
      setUser(null);
    }
  }, []);

  const refreshProfile = useCallback(async () => {
    const profile = await authService.getProfile();
    setUser(profile);
    return profile;
  }, []);

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(user),
      isInitializing,
      login,
      register,
      logout,
      refreshProfile,
    }),
    [user, isInitializing, login, register, logout, refreshProfile]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
