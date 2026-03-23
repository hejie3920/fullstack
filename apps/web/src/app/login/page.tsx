/**
 * 登录页面
 *
 * 学习要点：
 * 1. react-hook-form：高性能表单库，减少不必要的重渲染
 * 2. zodResolver：将 Zod schema 集成到 react-hook-form，自动验证
 * 3. 错误处理：表单验证错误 + API 错误分开处理
 * 4. 加载状态：防止重复提交
 */
"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { loginSchema, type LoginFormData } from "@enterprise-todo/shared";
import { useAuthStore } from "@/store/auth-store";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { LogIn } from "lucide-react";

export default function LoginPage() {
    const router = useRouter();
    const { login, user, isLoading, error, clearError } = useAuthStore();
    const [apiError, setApiError] = useState<string | null>(null);

    // react-hook-form 初始化
    const {
        register, // 注册表单字段
        handleSubmit, // 包裹提交处理函数（自动验证）
        formState: { errors }, // 字段级验证错误
    } = useForm<LoginFormData>({
        resolver: zodResolver(loginSchema), // 使用 Zod schema 验证
        defaultValues: {
            email: "",
            password: "",
        },
    });

    // 如果已登录，直接跳转仪表盘
    useEffect(() => {
        if (user) {
            router.replace("/dashboard");
        }
    }, [user, router]);

    // 清除上一次的错误
    useEffect(() => {
        clearError();
        setApiError(null);
    }, [clearError]);

    /**
     * 表单提交处理
     *
     * handleSubmit 会先执行 Zod 验证，通过后才调用此函数
     */
    const onSubmit = async (data: LoginFormData) => {
        setApiError(null);
        try {
            await login(data.email, data.password);
            router.push("/dashboard");
        } catch {
            setApiError(error || "登录失败，请检查邮箱和密码");
        }
    };

    return (
        <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-blue-50 via-white to-purple-50 px-4">
            <div className="w-full max-w-md">
                {/* 标题 */}
                <div className="mb-8 text-center">
                    <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-blue-600 shadow-lg shadow-blue-200">
                        <LogIn className="h-7 w-7 text-white" />
                    </div>
                    <h1 className="text-2xl font-bold text-gray-900">登录到 TodoList</h1>
                    <p className="mt-2 text-sm text-gray-500">企业级任务管理系统</p>
                </div>

                {/* 表单卡片 */}
                <div className="rounded-xl border border-gray-200 bg-white p-8 shadow-sm">
                    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
                        {/* API 错误提示 */}
                        {(apiError || error) && (
                            <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700 border border-red-200">
                                {apiError || error}
                            </div>
                        )}

                        {/* 邮箱输入框 */}
                        <Input
                            label="邮箱地址"
                            type="email"
                            placeholder="your@email.com"
                            autoComplete="email"
                            error={errors.email?.message}
                            {...register("email")}
                        />

                        {/* 密码输入框 */}
                        <Input
                            label="密码"
                            type="password"
                            placeholder="请输入密码"
                            autoComplete="current-password"
                            error={errors.password?.message}
                            {...register("password")}
                        />

                        {/* 提交按钮 */}
                        <Button type="submit" className="w-full" size="lg" isLoading={isLoading}>
                            登录
                        </Button>
                    </form>

                    {/* 注册链接 */}
                    <div className="mt-6 text-center text-sm text-gray-500">
                        还没有账号？{" "}
                        <Link
                            href="/register"
                            className="font-medium text-blue-600 hover:text-blue-500 transition-colors"
                        >
                            立即注册
                        </Link>
                    </div>
                </div>

                {/* 底部信息 */}
                <p className="mt-6 text-center text-xs text-gray-400">学习项目 · Next.js + FastAPI + PostgreSQL</p>
            </div>
        </div>
    );
}
