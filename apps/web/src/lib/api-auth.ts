/**
 * 认证 API 服务
 *
 * 封装所有认证相关的 HTTP 请求。
 * 组件通过调用这些函数与后端交互，而不是直接使用 axios。
 *
 * 学习要点：
 * - 将 API 调用抽象为独立模块，方便维护和测试
 * - 返回值类型与 shared 包保持一致
 */
import type { AuthResponse, LoginRequest, RegisterRequest } from "@enterprise-todo/shared";
import apiClient, { setTokens, clearTokens } from "./api-client";

/**
 * 用户登录
 *
 * 后端返回 access_token + refresh_token，前端自动存储
 */
export async function login(data: LoginRequest): Promise<AuthResponse> {
    const res = await apiClient.post("/auth/login", data);
    const authData = res.data as AuthResponse;

    // 存储 Token 到 localStorage
    setTokens(
        authData.accessToken || (res.data as Record<string, string>).access_token,
        (res.data as Record<string, string>).refresh_token,
    );

    return authData;
}

/**
 * 用户注册
 */
export async function register(data: RegisterRequest): Promise<AuthResponse> {
    const res = await apiClient.post("/auth/register", data);
    const authData = res.data as AuthResponse;

    setTokens(
        authData.accessToken || (res.data as Record<string, string>).access_token,
        (res.data as Record<string, string>).refresh_token,
    );

    return authData;
}

/**
 * 退出登录
 *
 * 通知后端将当前 Token 加入黑名单，然后清除本地存储
 */
export async function logout(): Promise<void> {
    try {
        await apiClient.post("/auth/logout");
    } catch {
        // 即使后端请求失败，也要清除本地 Token
    }
    clearTokens();
}

/**
 * 获取当前用户信息
 */
export async function getCurrentUser() {
    const res = await apiClient.get("/auth/me");
    return res.data;
}
