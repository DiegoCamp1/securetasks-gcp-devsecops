import api from "./client";
import type { TokenResponse, MeResponse } from "../types/auth";

export async function login(email: string, password: string): Promise<TokenResponse> {
  const res = await api.post<TokenResponse>("/auth/login", { email, password });
  return res.data;
}

export async function register(email: string, password: string): Promise<TokenResponse> {
  const res = await api.post<TokenResponse>("/auth/register", { email, password });
  return res.data;
}

export async function me(): Promise<MeResponse> {
  const res = await api.get<MeResponse>("/auth/me");
  return res.data;
}
