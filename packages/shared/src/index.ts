/**
 * 共享包入口文件
 *
 * 导出所有前后端共享的类型定义和验证 schema。
 * 前端通过 `import { ... } from "@enterprise-todo/shared"` 使用。
 */

// 导出所有类型定义
export * from "./types/index.js";

// 导出所有验证 schema
export * from "./validators/index.js";
