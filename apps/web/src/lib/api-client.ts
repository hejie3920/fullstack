/**
 * Axios API 客户端
 *
 * 学习要点：
 * 1. 统一封装所有 HTTP 请求，避免在每个组件中重复配置
 * 2. 请求拦截器：自动附加 JWT Token
 * 3. 响应拦截器：统一错误处理、Token 过期自动刷新
 * 4. 使用 axios.create() 创建独立实例，不污染全局
 *
 * 架构：
 *   组件 -> apiClient.get/post/... -> 请求拦截器(附加Token)
 *   -> 发送请求 -> 响应拦截器(错误处理) -> 返回数据
 */
import axios, { type AxiosError, type AxiosInstance, type InternalAxiosRequestConfig } from "axios";

// ============================
// 创建 Axios 实例
// ============================

/**
 * API 基础地址
 *
 * Next.js 的 rewrites 功能会将 /api 代理到后端，
 * 所以前端直接请求 /api 即可（同域，无跨域问题）
 */
const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "";

export const apiClient: AxiosInstance = axios.create({
    baseURL: `${BASE_URL}/api/v1`, // 所有请求自动加上 /api/v1 前缀
    timeout: 15000, // 15秒超时
    headers: {
        "Content-Type": "application/json",
    },
});

// ============================
// Token 管理
// ============================

/** 本地存储 key 名 */
const TOKEN_KEY = "access_token";
const REFRESH_TOKEN_KEY = "refresh_token";

/** 获取存储的 Token */
export function getAccessToken(): string | null {
    if (typeof window === "undefined") return null; // 服务端渲染时无 localStorage
    return localStorage.getItem(TOKEN_KEY);
}

/** 获取存储的 Refresh Token */
export function getRefreshToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem(REFRESH_TOKEN_KEY);
}

/** 保存 Token */
export function setTokens(accessToken: string, refreshToken?: string): void {
    localStorage.setItem(TOKEN_KEY, accessToken);
    if (refreshToken) {
        localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
    }
}

/** 清除 Token（退出登录时调用） */
export function clearTokens(): void {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
}

// ============================
// 请求拦截器
// ============================
apiClient.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
        // 自动给每个请求附上 Authorization 头
        const token = getAccessToken();
        if (token && config.headers) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    },
);

// ============================
// 响应拦截器
// ============================

/**
 * 标志位：是否正在刷新 Token
 *
 * 防止多个请求同时触发 refresh，造成竞态条件
 */
let isRefreshing = false;

/**
 * 等待 Token 刷新的请求队列
 *
 * 当一个请求发现 Token 过期时，后续请求先排队等待，
 * 等刷新完成后统一重试
 */
let refreshSubscribers: Array<(token: string) => void> = [];

/** 通知所有等待的请求：Token 已刷新 */
function onTokenRefreshed(newToken: string) {
    refreshSubscribers.forEach((callback) => callback(newToken));
    refreshSubscribers = [];
}

/** 将请求加入等待队列 */
function addRefreshSubscriber(callback: (token: string) => void) {
    refreshSubscribers.push(callback);
}

apiClient.interceptors.response.use(
    // 成功响应直接返回
    (response) => response,

    // 错误响应处理
    async (error: AxiosError) => {
        const originalRequest = error.config as InternalAxiosRequestConfig & {
            _retry?: boolean;
        };

        // 401 Unauthorized：Token 可能过期
        if (error.response?.status === 401 && !originalRequest._retry) {
            // 排除登录/注册/刷新请求本身，避免死循环
            const url = originalRequest.url || "";
            if (url.includes("/auth/login") || url.includes("/auth/register") || url.includes("/auth/refresh")) {
                return Promise.reject(error);
            }

            // 标记已重试，防止无限循环
            originalRequest._retry = true;

            if (!isRefreshing) {
                isRefreshing = true;

                try {
                    // 尝试用 Refresh Token 获取新的 Access Token
                    const refreshToken = getRefreshToken();
                    if (!refreshToken) {
                        throw new Error("没有 Refresh Token");
                    }

                    const response = await axios.post(`${BASE_URL}/api/v1/auth/refresh`, {
                        refresh_token: refreshToken,
                    });

                    const newToken = response.data.access_token;
                    const newRefreshToken = response.data.refresh_token;

                    // 保存新 Token
                    setTokens(newToken, newRefreshToken);

                    // 通知所有等待的请求
                    onTokenRefreshed(newToken);
                    isRefreshing = false;

                    // 用新 Token 重试原始请求
                    originalRequest.headers.Authorization = `Bearer ${newToken}`;
                    return apiClient(originalRequest);
                } catch {
                    // Refresh 也失败了，清除登录状态，跳转登录页
                    isRefreshing = false;
                    refreshSubscribers = [];
                    clearTokens();

                    // 只在浏览器环境跳转
                    if (typeof window !== "undefined") {
                        window.location.href = "/login";
                    }
                    return Promise.reject(error);
                }
            } else {
                // 其他请求排队等待 Token 刷新完成
                return new Promise((resolve) => {
                    addRefreshSubscriber((newToken: string) => {
                        originalRequest.headers.Authorization = `Bearer ${newToken}`;
                        resolve(apiClient(originalRequest));
                    });
                });
            }
        }

        return Promise.reject(error);
    },
);

export default apiClient;
