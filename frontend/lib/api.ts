/**
 * Thin fetch wrapper for the icec-web API.
 *
 * Reads the bearer token from localStorage on the client; on the
 * server it falls back to whatever the caller provides. Errors are
 * thrown as ApiError so callers can branch on status / problem code.
 */

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string | undefined,
    message: string,
    public detail?: string,
  ) {
    super(message);
  }
}

type FetchOpts = {
  method?: "GET" | "POST" | "PUT" | "DELETE" | "PATCH";
  body?: unknown;
  headers?: Record<string, string>;
  token?: string | null;
  signal?: AbortSignal;
  formData?: FormData;
};

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("icec_token");
}

export async function apiFetch<T>(path: string, opts: FetchOpts = {}): Promise<T> {
  const token = opts.token !== undefined ? opts.token : getToken();
  const headers: Record<string, string> = {
    Accept: "application/json",
    ...(opts.headers ?? {}),
  };
  if (token) headers.Authorization = `Bearer ${token}`;
  let body: BodyInit | undefined;
  if (opts.formData) {
    body = opts.formData;
  } else if (opts.body !== undefined) {
    headers["Content-Type"] ??= "application/json";
    body = JSON.stringify(opts.body);
  }
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: opts.method ?? "GET",
    headers,
    body,
    signal: opts.signal,
    cache: "no-store",
  });
  if (!res.ok) {
    let parsed: { code?: string; title?: string; detail?: string } = {};
    try {
      parsed = await res.json();
    } catch {
      // fall through
    }
    throw new ApiError(
      res.status,
      parsed.code,
      parsed.title ?? `HTTP ${res.status}`,
      parsed.detail,
    );
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}
