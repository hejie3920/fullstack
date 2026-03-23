/**
 * 认证守卫组件
 *
 * 学习要点：
 * 1. 路由守卫（Route Guard）：未登录时自动跳转到登录页
 * 2. 在 Next.js App Router 中用客户端组件包裹受保护页面
 * 3. 初始化时调用 checkAuth() 验证 Token 是否有效
 *
 * 使用方式：
 *   <AuthGuard>
 *     <DashboardPage />  // 只有登录后才能看到
 *   </AuthGuard>
 */
"use client";

import { useEffect, type ReactNode } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/store/auth-store";
import { Loader2 } from "lucide-react";

interface AuthGuardProps {
    children: ReactNode;
}

export function AuthGuard({ children }: AuthGuardProps) {
    const router = useRouter();
    const { user, isLoading, isInitialized, checkAuth } = useAuthStore();

    // 组件挂载时检查认证状态
    useEffect(() => {
        if (!isInitialized) {
            checkAuth();
        }
    }, [isInitialized, checkAuth]);

    // 认证检查完成后，如果未登录则跳转
    useEffect(() => {
        if (isInitialized && !user && !isLoading) {
            router.replace("/login");
        }
    }, [isInitialized, user, isLoading, router]);

    // 正在检查认证状态，显示加载界面
    if (!isInitialized || isLoading) {
        return (
            <div className="flex h-screen items-center justify-center bg-gray-50">
                <div className="flex flex-col items-center gap-3">
                    <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
                    <p className="text-sm text-gray-500">正在验证登录状态...</p>
                </div>
            </div>
        );
    }

    // 未登录（等待跳转中）
    if (!user) {
        return null;
    }

    // 已登录，渲染子内容
    return <>{children}</>;
}
