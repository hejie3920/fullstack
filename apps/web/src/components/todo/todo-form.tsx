/**
 * Todo 创建/编辑表单组件
 *
 * 学习要点：
 * 1. 同一个表单组件处理「创建」和「编辑」两种模式
 * 2. 通过 initialData 判断当前模式
 * 3. 表单 reset() 可以重置到初始值
 */
"use client";

import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { createTodoSchema, type CreateTodoFormData } from "@enterprise-todo/shared";
import type { Todo } from "@enterprise-todo/shared";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useTodoStore } from "@/store/todo-store";
import toast from "react-hot-toast";

interface TodoFormProps {
    /** 编辑模式下传入现有数据 */
    initialData?: Todo;
    /** 提交成功后的回调 */
    onSuccess?: () => void;
}

export function TodoForm({ initialData, onSuccess }: TodoFormProps) {
    const { addTodo, updateTodo } = useTodoStore();
    const isEditing = !!initialData;

    const {
        register,
        handleSubmit,
        reset,
        formState: { errors, isSubmitting },
    } = useForm<CreateTodoFormData>({
        resolver: zodResolver(createTodoSchema),
        defaultValues: {
            title: initialData?.title || "",
            description: initialData?.description || "",
            priority: initialData?.priority || "medium",
            dueDate: initialData?.dueDate || undefined,
        },
    });

    // 当 initialData 变化时重置表单
    useEffect(() => {
        if (initialData) {
            reset({
                title: initialData.title,
                description: initialData.description || "",
                priority: initialData.priority,
                dueDate: initialData.dueDate || undefined,
            });
        }
    }, [initialData, reset]);

    const onSubmit = async (data: CreateTodoFormData) => {
        try {
            if (isEditing && initialData) {
                await updateTodo(initialData.id, data);
                toast.success("更新成功");
            } else {
                await addTodo(data);
                toast.success("创建成功 🎉");
                reset(); // 创建模式下清空表单
            }
            onSuccess?.();
        } catch {
            toast.error(isEditing ? "更新失败" : "创建失败");
        }
    };

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            {/* 标题 */}
            <Input label="标题" placeholder="今天要做什么？" error={errors.title?.message} {...register("title")} />

            {/* 描述 */}
            <div className="space-y-1.5">
                <label className="block text-sm font-medium text-gray-700">描述（可选）</label>
                <textarea
                    className="block w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900 placeholder:text-gray-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 resize-none"
                    rows={3}
                    placeholder="添加更多详情..."
                    {...register("description")}
                />
                {errors.description && <p className="text-sm text-red-600">{errors.description.message}</p>}
            </div>

            {/* 优先级 + 截止日期 */}
            <div className="grid grid-cols-2 gap-4">
                {/* 优先级选择 */}
                <div className="space-y-1.5">
                    <label className="block text-sm font-medium text-gray-700">优先级</label>
                    <select
                        className="block w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                        {...register("priority")}
                    >
                        <option value="low">🟢 低</option>
                        <option value="medium">🟡 中</option>
                        <option value="high">🔴 高</option>
                    </select>
                </div>

                {/* 截止日期 */}
                <Input
                    label="截止日期（可选）"
                    type="datetime-local"
                    {...register("dueDate")}
                    error={errors.dueDate?.message}
                />
            </div>

            {/* 操作按钮 */}
            <div className="flex justify-end gap-3 pt-2">
                <Button type="submit" isLoading={isSubmitting}>
                    {isEditing ? "保存修改" : "创建 Todo"}
                </Button>
            </div>
        </form>
    );
}
