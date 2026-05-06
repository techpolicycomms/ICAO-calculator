"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { apiFetch } from "./api";

type Session = {
  token: string;
  agencyId: string;
  role: string;
  expiresAt: number;
};

type AuthContextValue = {
  session: Session | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

const STORAGE_KEY = "icec_session";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (raw) {
      try {
        const parsed = JSON.parse(raw) as Session;
        if (parsed.expiresAt > Date.now()) {
          setSession(parsed);
          window.localStorage.setItem("icec_token", parsed.token);
        }
      } catch {
        // ignore
      }
    }
    setLoading(false);
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const r = await apiFetch<{
      access_token: string;
      expires_in: number;
      role: string;
      agency_id: string;
    }>("/v1/auth/login", { method: "POST", body: { email, password } });
    const session: Session = {
      token: r.access_token,
      agencyId: r.agency_id,
      role: r.role,
      expiresAt: Date.now() + r.expires_in * 1000,
    };
    window.localStorage.setItem("icec_token", session.token);
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
    setSession(session);
  }, []);

  const logout = useCallback(() => {
    window.localStorage.removeItem("icec_token");
    window.localStorage.removeItem(STORAGE_KEY);
    setSession(null);
  }, []);

  return (
    <AuthContext.Provider value={{ session, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}
