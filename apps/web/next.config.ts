import type { NextConfig } from "next";

/**
 * Next.js 配置
 *
 * 关键配置说明：
 * - output: "standalone" 用于 Docker 部署，生成独立运行的 Node.js 服务
 * - rewrites: 将 /api 请求代理到 FastAPI 后端，避免跨域问题
 */
const nextConfig: NextConfig = {
    /* 生产部署时启用 standalone 模式（Docker 需要） */
    // output: "standalone",

    /**
     * 转译 workspace 包
     *
     * monorepo 中的 shared 包使用 TypeScript 编写，
     * Next.js 默认不会编译 node_modules 中的包，
     * 需要显式声明让 Next.js 转译它
     */
    transpilePackages: ["@enterprise-todo/shared"],

    /* API 代理：开发环境将 /api 请求转发到 FastAPI 后端 */
    async rewrites() {
        return [
            {
                source: "/api/:path*",
                destination: "http://localhost:8000/api/:path*",
            },
        ];
    },
};

export default nextConfig;
