/**
 * 通用模态弹窗组件
 *
 * 学习要点：
 * 1. Portal 模式：弹窗渲染在 body 层级，避免被父元素 overflow: hidden 裁剪
 * 2. 点击遮罩关闭 + ESC 键关闭
 * 3. 动画过渡：使用 Tailwind 的 transition 实现淡入淡出
 * 4. 可访问性（a11y）：role="dialog"、aria-modal
 */
"use client";

import { useEffect, useCallback, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { cn } from "@/lib/utils";
import { X } from "lucide-react";

/** Modal Props */
interface ModalProps {
    /** 是否打开 */
    isOpen: boolean;
    /** 关闭回调 */
    onClose: () => void;
    /** 标题 */
    title?: string;
    /** 子内容 */
    children: ReactNode;
    /** 宽度 */
    size?: "sm" | "md" | "lg";
    /** 点击遮罩是否关闭（默认 true） */
    closeOnOverlay?: boolean;
}

/** 弹窗尺寸映射 */
const sizeStyles = {
    sm: "max-w-sm",
    md: "max-w-lg",
    lg: "max-w-2xl",
};

/**
 * 模态弹窗
 *
 * 使用示例：
 *   <Modal isOpen={show} onClose={() => setShow(false)} title="新建 Todo">
 *     <form>...</form>
 *   </Modal>
 */
export function Modal({ isOpen, onClose, title, children, size = "md", closeOnOverlay = true }: ModalProps) {
    // ESC 键关闭
    const handleKeyDown = useCallback(
        (e: KeyboardEvent) => {
            if (e.key === "Escape") onClose();
        },
        [onClose],
    );

    useEffect(() => {
        if (isOpen) {
            document.addEventListener("keydown", handleKeyDown);
            // 禁止背景滚动
            document.body.style.overflow = "hidden";
        }
        return () => {
            document.removeEventListener("keydown", handleKeyDown);
            document.body.style.overflow = "";
        };
    }, [isOpen, handleKeyDown]);

    // 未打开时不渲染
    if (!isOpen) return null;

    // 使用 Portal 渲染到 body 层级
    return createPortal(
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4" role="dialog" aria-modal="true">
            {/* 半透明遮罩层 */}
            <div
                className="absolute inset-0 bg-black/50 backdrop-blur-sm transition-opacity"
                onClick={closeOnOverlay ? onClose : undefined}
                aria-hidden="true"
            />

            {/* 弹窗主体 */}
            <div
                className={cn(
                    "relative w-full rounded-xl bg-white shadow-2xl",
                    "transform transition-all duration-200",
                    "animate-in fade-in zoom-in-95",
                    sizeStyles[size],
                )}
            >
                {/* 标题栏 */}
                {title && (
                    <div className="flex items-center justify-between border-b border-gray-200 px-6 py-4">
                        <h2 className="text-lg font-semibold text-gray-900">{title}</h2>
                        <button
                            onClick={onClose}
                            className="rounded-lg p-1 text-gray-400 hover:bg-gray-100 hover:text-gray-600 transition-colors"
                            aria-label="关闭"
                        >
                            <X className="h-5 w-5" />
                        </button>
                    </div>
                )}

                {/* 内容区域 */}
                <div className="px-6 py-4">{children}</div>
            </div>
        </div>,
        document.body,
    );
}
