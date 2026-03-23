/**
 * 通用输入框组件
 *
 * 学习要点：
 * 1. 将 label、error 和 input 封装在一起，减少表单代码量
 * 2. forwardRef 支持 react-hook-form 的 register 函数
 * 3. 错误状态自动变色，提升用户体验
 */
"use client";

import { forwardRef } from "react";
import { cn } from "@/lib/utils";

/** 输入框 Props */
interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
    /** 标签文本 */
    label?: string;
    /** 错误信息 */
    error?: string;
    /** 帮助文本 */
    helperText?: string;
}

/**
 * 通用输入框
 *
 * 使用示例：
 *   <Input label="邮箱" error={errors.email?.message} {...register("email")} />
 */
export const Input = forwardRef<HTMLInputElement, InputProps>(
    ({ className, label, error, helperText, id, ...props }, ref) => {
        const inputId = id || props.name || label;

        return (
            <div className="space-y-1.5">
                {/* 标签 */}
                {label && (
                    <label htmlFor={inputId} className="block text-sm font-medium text-gray-700">
                        {label}
                    </label>
                )}

                {/* 输入框 */}
                <input
                    ref={ref}
                    id={inputId}
                    className={cn(
                        // 基础样式
                        "block w-full rounded-lg border px-3 py-2",
                        "text-gray-900 placeholder:text-gray-400",
                        "transition-colors duration-200",
                        "focus:outline-none focus:ring-2 focus:ring-offset-0",
                        // 默认样式 vs 错误样式
                        error
                            ? "border-red-300 focus:border-red-500 focus:ring-red-500/20"
                            : "border-gray-300 focus:border-blue-500 focus:ring-blue-500/20",
                        // 禁用样式
                        "disabled:bg-gray-50 disabled:text-gray-500 disabled:cursor-not-allowed",
                        className,
                    )}
                    {...props}
                />

                {/* 错误信息 */}
                {error && (
                    <p className="text-sm text-red-600" role="alert">
                        {error}
                    </p>
                )}

                {/* 帮助文本 */}
                {!error && helperText && <p className="text-sm text-gray-500">{helperText}</p>}
            </div>
        );
    },
);

Input.displayName = "Input";
