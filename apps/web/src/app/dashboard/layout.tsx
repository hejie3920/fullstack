/**
 * 仪表盘布局
 *
 * 受 AuthGuard 保护的路由布局。
 * 所有 /dashboard 下的页面都会被认证守卫包裹。
 */
import { AuthGuard } from "@/components/auth-guard";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
    return <AuthGuard>{children}</AuthGuard>;
}
