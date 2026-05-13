"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { ApiError, apiFetch, clearStoredToken, getStoredToken, setStoredToken } from "./api";
import type { AuthResponse, UserMe, UserRole } from "@/types/api";

interface AuthContextValue {
  user: UserMe | null;
  isLoading: boolean;
  hydrated: boolean;
  hasToken: boolean;
  login: (email: string, password: string) => Promise<UserMe>;
  loginWithGoogle: (credential: string, language?: "en" | "ta") => Promise<UserMe>;
  register: (input: RegisterInput) => Promise<UserMe>;
  logout: () => void;
  refresh: () => Promise<void>;
}

interface RegisterInput {
  email: string;
  password: string;
  name: string;
  role?: UserRole;
  preferred_language?: "en" | "ta";
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const queryClient = useQueryClient();
  const [hasToken, setHasToken] = useState(false);
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    setHasToken(Boolean(getStoredToken()));
    setHydrated(true);
  }, []);

  const meQuery = useQuery<UserMe | null>({
    queryKey: ["auth", "me"],
    enabled: hydrated && hasToken,
    queryFn: async () => {
      try {
        return await apiFetch<UserMe>("/api/auth/me");
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          clearStoredToken();
          setHasToken(false);
          return null;
        }
        throw err;
      }
    },
  });

  const login = useCallback(
    async (email: string, password: string): Promise<UserMe> => {
      const data = await apiFetch<AuthResponse>("/api/auth/login", {
        method: "POST",
        auth: false,
        body: { email, password },
      });
      setStoredToken(data.access_token);
      setHasToken(true);
      queryClient.setQueryData(["auth", "me"], data.user);
      return data.user;
    },
    [queryClient],
  );

  const loginWithGoogle = useCallback(
    async (credential: string, language: "en" | "ta" = "en"): Promise<UserMe> => {
      const data = await apiFetch<AuthResponse>("/api/auth/google", {
        method: "POST",
        auth: false,
        body: { credential, preferred_language: language },
      });
      setStoredToken(data.access_token);
      setHasToken(true);
      queryClient.setQueryData(["auth", "me"], data.user);
      return data.user;
    },
    [queryClient],
  );

  const register = useCallback(
    async (input: RegisterInput): Promise<UserMe> => {
      const data = await apiFetch<AuthResponse>("/api/auth/register", {
        method: "POST",
        auth: false,
        body: input,
      });
      setStoredToken(data.access_token);
      setHasToken(true);
      queryClient.setQueryData(["auth", "me"], data.user);
      return data.user;
    },
    [queryClient],
  );

  const logout = useCallback(() => {
    clearStoredToken();
    setHasToken(false);
    queryClient.setQueryData(["auth", "me"], null);
    queryClient.removeQueries({ queryKey: ["auth", "me"] });
  }, [queryClient]);

  const refresh = useCallback(async () => {
    await queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
  }, [queryClient]);

  const value: AuthContextValue = {
    user: meQuery.data ?? null,
    isLoading: hasToken && (meQuery.isPending || !hydrated),
    hydrated,
    hasToken,
    login,
    loginWithGoogle,
    register,
    logout,
    refresh,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
