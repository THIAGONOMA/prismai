import { apiFetch, setToken, clearToken } from "./client";

export const authApi = {
  login: async (username: string, password: string) => {
    const res = await apiFetch<{ access_token: string }>("/v1/auth/token", {
      method: "POST",
      json: { username, password },
    });
    setToken(res.access_token);
    return res;
  },
  logout: () => clearToken(),
};
