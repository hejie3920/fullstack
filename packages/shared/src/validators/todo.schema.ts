/**
 * Todo 相关 Zod 验证 schema
 *
 * 用于前端创建/编辑 Todo 时的表单验证。
 */
import { z } from "zod";

/** Todo 状态枚举值 */
export const todoStatusEnum = z.enum(["pending", "in_progress", "completed", "archived"]);

/** Todo 优先级枚举值 */
export const todoPriorityEnum = z.enum(["low", "medium", "high"]);

/** 创建 Todo 表单验证 */
export const createTodoSchema = z.object({
    title: z.string().min(1, "标题不能为空").max(200, "标题最多200个字符"),
    description: z.string().max(2000, "描述最多2000个字符").optional(),
    priority: todoPriorityEnum.default("medium"),
    dueDate: z.string().datetime().optional(),
    tagIds: z.array(z.string().uuid()).optional(),
});

/** 更新 Todo 表单验证 */
export const updateTodoSchema = z.object({
    title: z.string().min(1, "标题不能为空").max(200, "标题最多200个字符").optional(),
    description: z.string().max(2000, "描述最多2000个字符").nullable().optional(),
    priority: todoPriorityEnum.optional(),
    dueDate: z.string().datetime().nullable().optional(),
    tagIds: z.array(z.string().uuid()).optional(),
});

/** 创建标签表单验证 */
export const createTagSchema = z.object({
    name: z.string().min(1, "标签名不能为空").max(50, "标签名最多50个字符"),
    color: z
        .string()
        .regex(/^#[0-9a-fA-F]{6}$/, "颜色格式不正确，请使用十六进制格式如 #FF5733")
        .default("#6B7280"),
});

/** 从 schema 推导类型 */
export type CreateTodoFormData = z.infer<typeof createTodoSchema>;
export type UpdateTodoFormData = z.infer<typeof updateTodoSchema>;
export type CreateTagFormData = z.infer<typeof createTagSchema>;
