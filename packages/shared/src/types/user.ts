/**
 * 用户相关类型定义
 *
 * 这些类型与后端 Pydantic 模型保持一致，
 * 确保前后端数据结构统一。
 */

/** 用户基本信息（不含敏感字段） */
export interface User {
    id: string;
    email: string;
    name: string;
    avatar: string | null;
    createdAt: string;
    updatedAt: string;
}
