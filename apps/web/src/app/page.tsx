/**
 * 首页（Landing Page）
 *
 * 未登录用户看到的介绍页面。
 * 已登录用户自动重定向到仪表盘。
 */
"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { getAccessToken } from "@/lib/api-client";
import { CheckCircle2, Zap, Shield, BarChart3, ArrowRight, ListTodo } from "lucide-react";

export default function HomePage() {
    const router = useRouter();

    // 如果已登录，直接跳转仪表盘
    useEffect(() => {
        const token = getAccessToken();
        if (token) {
            router.replace("/dashboard");
        }
    }, [router]);

    return (
        <div className="min-h-screen bg-gradient-to-b from-white to-gray-50">
            {/* 导航栏 */}
            <header className="border-b border-gray-100">
                <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
                    <div className="flex items-center gap-3">
                        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-600">
                            <ListTodo className="h-5 w-5 text-white" />
                        </div>
                        <span className="text-lg font-semibold text-gray-900">企业级 TodoList</span>
                    </div>
                    <div className="flex items-center gap-3">
                        <Link
                            href="/login"
                            className="rounded-lg px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-100 transition-colors"
                        >
                            登录
                        </Link>
                        <Link
                            href="/register"
                            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 transition-colors shadow-sm"
                        >
                            免费注册
                        </Link>
                    </div>
                </div>
            </header>

            {/* Hero 区域 */}
            <section className="mx-auto max-w-6xl px-6 pt-20 pb-16 text-center">
                <div className="inline-flex items-center gap-2 rounded-full bg-blue-50 px-4 py-1.5 text-sm text-blue-600 mb-6">
                    <Zap className="h-4 w-4" />
                    全栈学习项目 · Next.js + FastAPI
                </div>

                <h1 className="text-5xl font-bold tracking-tight text-gray-900 leading-tight">
                    高效管理你的
                    <br />
                    <span className="text-blue-600">每一个任务</span>
                </h1>

                <p className="mx-auto mt-6 max-w-2xl text-lg text-gray-500 leading-relaxed">
                    基于 Next.js 15 + FastAPI + PostgreSQL 构建的企业级任务管理系统。
                    支持实时同步、智能筛选、批量操作，帮助你保持高效。
                </p>

                <div className="mt-10 flex items-center justify-center gap-4">
                    <Link
                        href="/register"
                        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-6 py-3 text-base font-medium text-white hover:bg-blue-700 transition-colors shadow-lg shadow-blue-200"
                    >
                        开始使用
                        <ArrowRight className="h-4 w-4" />
                    </Link>
                    <Link
                        href="/login"
                        className="inline-flex items-center gap-2 rounded-lg border border-gray-300 px-6 py-3 text-base font-medium text-gray-700 hover:bg-gray-50 transition-colors"
                    >
                        已有账号
                    </Link>
                </div>
            </section>

            {/* 特性区域 */}
            <section className="mx-auto max-w-6xl px-6 py-16">
                <div className="grid grid-cols-1 gap-8 md:grid-cols-3">
                    {/* 特性卡片 */}
                    {[
                        {
                            icon: CheckCircle2,
                            title: "智能任务管理",
                            desc: "支持优先级、标签、状态筛选，快速定位你的待办事项。",
                            color: "text-green-600 bg-green-50",
                        },
                        {
                            icon: Shield,
                            title: "安全可靠",
                            desc: "JWT + Refresh Token 双令牌认证，Redis 缓存加速，数据安全有保障。",
                            color: "text-blue-600 bg-blue-50",
                        },
                        {
                            icon: BarChart3,
                            title: "实时同步",
                            desc: "WebSocket 推送实时更新，多设备数据秒级同步。",
                            color: "text-purple-600 bg-purple-50",
                        },
                    ].map((feature) => (
                        <div
                            key={feature.title}
                            className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm hover:shadow-md transition-shadow"
                        >
                            <div
                                className={`inline-flex h-10 w-10 items-center justify-center rounded-lg ${feature.color}`}
                            >
                                <feature.icon className="h-5 w-5" />
                            </div>
                            <h3 className="mt-4 text-lg font-semibold text-gray-900">{feature.title}</h3>
                            <p className="mt-2 text-sm text-gray-500 leading-relaxed">{feature.desc}</p>
                        </div>
                    ))}
                </div>
            </section>

            {/* 底部 */}
            <footer className="border-t border-gray-100 py-8 text-center text-sm text-gray-400">
                企业级 TodoList 学习项目 ·{" "}
                <a
                    href="https://github.com"
                    className="text-blue-500 hover:underline"
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    GitHub
                </a>
            </footer>
        </div>
    );
}
