# ============================================
# Next.js 前端 Dockerfile（多阶段构建）
# ============================================
#
# 三阶段构建：
#   阶段1 (deps):    安装 Node.js 依赖
#   阶段2 (builder): 构建 Next.js 应用
#   阶段3 (runner):  运行最终的 standalone 应用
#
# 构建命令：
#   docker build -t enterprise-todo-web .

# ============================================
# 阶段1：安装依赖
# ============================================
FROM node:20-alpine AS deps

# Alpine 需要 libc6-compat 兼容一些 npm 包
RUN apk add --no-cache libc6-compat

WORKDIR /app

# 复制包管理文件
COPY package.json pnpm-lock.yaml* ./

# 安装 pnpm 并安装依赖
RUN corepack enable && corepack prepare pnpm@latest --activate
RUN pnpm install --frozen-lockfile

# ============================================
# 阶段2：构建应用
# ============================================
FROM node:20-alpine AS builder

WORKDIR /app

# 从 deps 阶段复制 node_modules
COPY --from=deps /app/node_modules ./node_modules
COPY . .

# 设置 Next.js 为 standalone 输出模式
# standalone 模式会生成独立的 Node.js 服务器，不需要 node_modules
ENV NEXT_TELEMETRY_DISABLED=1

RUN corepack enable && corepack prepare pnpm@latest --activate
RUN pnpm build

# ============================================
# 阶段3：运行阶段
# ============================================
FROM node:20-alpine AS runner

WORKDIR /app

# 设置生产环境
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1

# 创建非 root 用户
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

# 复制 public 静态资源
COPY --from=builder /app/public ./public

# 复制 standalone 构建产物
# Next.js standalone 模式输出结构：
# .next/standalone/        → 独立的 Node.js 服务器
# .next/static/            → 静态资源（JS、CSS）
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

# 切换到非 root 用户
USER nextjs

# 暴露端口
EXPOSE 3000

ENV PORT=3000
ENV HOSTNAME="0.0.0.0"

# 启动 Next.js standalone 服务器
CMD ["node", "server.js"]
