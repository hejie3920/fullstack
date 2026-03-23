/**
 * 注册页面
 *
 * 与登录页类似，但表单字段更多（含姓名和确认密码）。
 * 使用 registerSchema 进行跨字段验证（密码一致性检查）。
 */
"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { registerSchema, type RegisterFormData } from "@enterprise-todo/shared";
import { useAuthStore } from "@/store/auth-store";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { UserPlus } from "lucide-react";

export default function RegisterPage() {
    const router = useRouter();
    const { register: signUp, user, isLoading, error, clearError } = useAuthStore();
    const [apiError, setApiError] = useState<string | null>(null);

    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<RegisterFormData>({
        resolver: zodResolver(registerSchema),
        defaultValues: {
            name: "",
            email: "",
            password: "",
            confirmPassword: "",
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

    const onSubmit = async (data: RegisterFormData) => {
        setApiError(null);
        try {
            await signUp(data.email, data.password, data.name);
            router.push("/dashboard");
        } catch {
            setApiError(error || "注册失败，请稍后重试");
        }
    };

    return (
        <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-green-50 via-white to-blue-50 px-4">
            <div className="w-full max-w-md">
                {/* 标题 */}
                <div className="mb-8 text-center">
                    <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-green-600 shadow-lg shadow-green-200">
                        <UserPlus className="h-7 w-7 text-white" />
                    </div>
                    <h1 className="text-2xl font-bold text-gray-900">创建新账号</h1>
                    <p className="mt-2 text-sm text-gray-500">开始使用企业级任务管理系统</p>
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

                        {/* 姓名 */}
                        <Input
                            label="姓名"
                            type="text"
                            placeholder="请输入姓名"
                            autoComplete="name"
                            error={errors.name?.message}
                            {...register("name")}
                        />

                        {/* 邮箱 */}
                        <Input
                            label="邮箱地址"
                            type="email"
                            placeholder="your@email.com"
                            autoComplete="email"
                            error={errors.email?.message}
                            {...register("email")}
                        />

                        {/* 密码 */}
                        <Input
                            label="密码"
                            type="password"
                            placeholder="至少8个字符"
                            autoComplete="new-password"
                            error={errors.password?.message}
                            {...register("password")}
                        />

                        {/* 确认密码 */}
                        <Input
                            label="确认密码"
                            type="password"
                            placeholder="请再次输入密码"
                            autoComplete="new-password"
                            error={errors.confirmPassword?.message}
                            {...register("confirmPassword")}
                        />

                        {/* 提交按钮 */}
                        <Button
                            type="submit"
                            className="w-full bg-green-600 hover:bg-green-700 focus:ring-green-500"
                            size="lg"
                            isLoading={isLoading}
                        >
                            注册
                        </Button>
                    </form>

                    {/* 登录链接 */}
                    <div className="mt-6 text-center text-sm text-gray-500">
                        已有账号？{" "}
                        <Link href="/login" className="font-medium text-blue-600 hover:text-blue-500 transition-colors">
                            立即登录
                        </Link>
                    </div>
                </div>

                {/* 底部信息 */}
                <p className="mt-6 text-center text-xs text-gray-400">学习项目 · Next.js + FastAPI + PostgreSQL</p>
            </div>
        </div>
    );
}
