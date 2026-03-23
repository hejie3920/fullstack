/**
 * 通用按钮组件
 *
 * 学习要点：
 * 1. forwardRef：允许父组件获取按钮 DOM 引用
 * 2. 变体（variant）模式：通过 prop 切换样式，避免重复创建组件
 * 3. 组合继承原生属性：ButtonHTMLAttributes 确保所有原生属性可用
 */
"use client";

import { forwardRef } from "react";
import { cn } from "@/lib/utils";
import { Loader2 } from "lucide-react";

/** 按钮变体样式映射 */
const variantStyles = {
    primary: "bg-blue-600 text-white hover:bg-blue-700 focus:ring-blue-500 shadow-sm",
    secondary: "bg-gray-100 text-gray-700 hover:bg-gray-200 focus:ring-gray-500",
    danger: "bg-red-600 text-white hover:bg-red-700 focus:ring-red-500 shadow-sm",
    ghost: "bg-transparent text-gray-600 hover:bg-gray-100 focus:ring-gray-500",
    outline: "border border-gray-300 text-gray-700 hover:bg-gray-50 focus:ring-blue-500",
} as const;

/** 按钮大小样式映射 */
const sizeStyles = {
    sm: "px-3 py-1.5 text-sm",
    md: "px-4 py-2 text-sm",
    lg: "px-6 py-3 text-base",
} as const;

/** 按钮 Props */
interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
    /** 样式变体 */
    variant?: keyof typeof variantStyles;
    /** 大小 */
    size?: keyof typeof sizeStyles;
    /** 加载状态 */
    isLoading?: boolean;
    /** 左侧图标 */
    leftIcon?: React.ReactNode;
}

/**
 * 通用按钮
 *
 * 使用示例：
 *   <Button variant="primary" isLoading={loading}>提交</Button>
 *   <Button variant="danger" size="sm">删除</Button>
 */
export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
    (
        { className, variant = "primary", size = "md", isLoading = false, leftIcon, disabled, children, ...props },
        ref,
    ) => {
        return (
            <button
                ref={ref}
                className={cn(
                    // 基础样式
                    "inline-flex items-center justify-center gap-2 rounded-lg font-medium",
                    "transition-all duration-200 ease-in-out",
                    "focus:outline-none focus:ring-2 focus:ring-offset-2",
                    "disabled:opacity-50 disabled:cursor-not-allowed",
                    // 变体 + 大小样式
                    variantStyles[variant],
                    sizeStyles[size],
                    className,
                )}
                disabled={disabled || isLoading}
                {...props}
            >
                {/* 加载动画 */}
                {isLoading && <Loader2 className="h-4 w-4 animate-spin" />}
                {/* 左侧图标 */}
                {!isLoading && leftIcon}
                {/* 按钮文本 */}
                {children}
            </button>
        );
    },
);

Button.displayName = "Button";
