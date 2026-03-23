import type { Metadata } from "next";
import "./globals.css";

/**
 * 网站元数据配置
 * 影响 SEO 和浏览器标签页显示
 */
export const metadata: Metadata = {
    title: "企业级 TodoList",
    description: "基于 Next.js + FastAPI 的企业级全栈 TodoList 学习项目",
};

/**
 * 根布局组件
 *
 * 这是 Next.js App Router 的最外层布局，所有页面都会被这个布局包裹。
 * 作用类似于传统 React 项目的 index.html + App.tsx
 */
export default function RootLayout({
    children,
}: Readonly<{
    children: React.ReactNode;
}>) {
    return (
        <html lang="zh-CN">
            <body className="antialiased">{children}</body>
        </html>
    );
}
