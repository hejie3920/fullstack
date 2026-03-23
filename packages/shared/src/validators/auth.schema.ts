/**
 * 认证相关 Zod 验证 schema
 *
 * 这些 schema 在前端用于表单验证，确保用户输入合法后再发送到后端。
 * 后端有对应的 Pydantic 模型做二次验证（双重保险）。
 *
 * 学习要点：
 * - Zod 是 TypeScript 优先的验证库，能自动推导类型
 * - z.infer<typeof schema> 可以从 schema 推导出 TypeScript 类型
 */
import { z } from "zod";

/** 登录表单验证 schema */
export const loginSchema = z.object({
    email: z.string().min(1, "邮箱不能为空").email("请输入有效的邮箱地址"),
    password: z.string().min(1, "密码不能为空"),
});

/** 注册表单验证 schema */
export const registerSchema = z
    .object({
        name: z.string().min(1, "姓名不能为空").max(50, "姓名最多50个字符"),
        email: z.string().min(1, "邮箱不能为空").email("请输入有效的邮箱地址"),
        password: z.string().min(8, "密码至少8个字符").max(100, "密码最多100个字符"),
        confirmPassword: z.string().min(1, "请确认密码"),
    })
    // refine 用于跨字段验证：确认密码是否一致
    .refine((data) => data.password === data.confirmPassword, {
        message: "两次密码输入不一致",
        path: ["confirmPassword"], // 错误信息显示在确认密码字段
    });

/** 从 schema 推导出的 TypeScript 类型 */
export type LoginFormData = z.infer<typeof loginSchema>;
export type RegisterFormData = z.infer<typeof registerSchema>;
