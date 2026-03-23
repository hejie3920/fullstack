/**
 * k6 负载测试脚本
 *
 * 测试 API 在高并发下的性能表现。
 *
 * 学习要点：
 * 1. k6 是用 Go 编写的现代化负载测试工具（Grafana 出品）
 * 2. 测试脚本用 JavaScript 编写，但实际由 Go 运行（高性能）
 * 3. VU (Virtual User) 模拟并发用户，每个 VU 独立执行测试函数
 * 4. 阈值 (thresholds) 定义通过/失败条件
 *
 * 安装 k6：
 *   brew install k6         (macOS)
 *   apt install k6          (Linux)
 *
 * 运行测试：
 *   k6 run scripts/load-test.js
 *
 * 运行指定并发和持续时间：
 *   k6 run --vus 100 --duration 30s scripts/load-test.js
 */

import http from "k6/http";
import { check, sleep, group } from "k6";
import { Rate, Trend } from "k6/metrics";

// ============================
// 自定义指标
// ============================
const errorRate = new Rate("errors"); // 错误率
const loginDuration = new Trend("login_duration"); // 登录耗时
const listTodosDuration = new Trend("list_todos_duration"); // 列表查询耗时
const createTodoDuration = new Trend("create_todo_duration"); // 创建耗时

// ============================
// 测试配置
// ============================
export const options = {
    // 阶段式负载（模拟真实流量模式）
    stages: [
        { duration: "30s", target: 50 }, // 30秒内 ramp up 到 50 VU
        { duration: "1m", target: 200 }, // 1分钟内 ramp up 到 200 VU
        { duration: "2m", target: 500 }, // 2分钟保持 500 VU（核心压测阶段）
        { duration: "1m", target: 1000 }, // 1分钟 ramp up 到 1000 VU（峰值测试）
        { duration: "30s", target: 0 }, // 30秒内 ramp down 到 0
    ],

    // 通过/失败阈值
    thresholds: {
        // HTTP 请求失败率 < 1%
        http_req_failed: ["rate<0.01"],
        // P95 延迟 < 200ms（目标：1000 QPS 下 p95 < 200ms）
        http_req_duration: ["p(95)<200", "p(99)<500"],
        // 自定义指标阈值
        errors: ["rate<0.05"],
        list_todos_duration: ["p(95)<150"],
        create_todo_duration: ["p(95)<300"],
    },
};

// ============================
// 测试配置
// ============================
const BASE_URL = __ENV.API_URL || "http://localhost:8000";
const API = `${BASE_URL}/api/v1`;

// ============================
// 辅助函数
// ============================

/**
 * 注册并登录用户，返回 access token
 */
function loginUser(vuId) {
    const email = `loadtest-${vuId}-${Date.now()}@test.com`;
    const password = "password123";

    // 注册
    const registerRes = http.post(
        `${API}/auth/register`,
        JSON.stringify({
            email: email,
            password: password,
            name: `Load Test User ${vuId}`,
        }),
        {
            headers: { "Content-Type": "application/json" },
        },
    );

    if (registerRes.status === 200 || registerRes.status === 201) {
        const data = JSON.parse(registerRes.body);
        return data.access_token;
    }

    // 如果注册失败（邮箱已存在），尝试登录
    const loginRes = http.post(
        `${API}/auth/login`,
        JSON.stringify({
            email: email,
            password: password,
        }),
        {
            headers: { "Content-Type": "application/json" },
        },
    );

    loginDuration.add(loginRes.timings.duration);

    if (loginRes.status === 200) {
        const data = JSON.parse(loginRes.body);
        return data.access_token;
    }

    return null;
}

/**
 * 带认证头的请求参数
 */
function authHeaders(token) {
    return {
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
        },
    };
}

// ============================
// 测试初始化（每个 VU 执行一次）
// ============================
export function setup() {
    // 创建一个共享的测试用户
    const res = http.post(
        `${API}/auth/register`,
        JSON.stringify({
            email: "k6-shared@test.com",
            password: "password123",
            name: "K6 Shared User",
        }),
        {
            headers: { "Content-Type": "application/json" },
        },
    );

    let token = null;
    if (res.status === 200 || res.status === 201) {
        token = JSON.parse(res.body).access_token;
    } else {
        // 已存在，登录
        const loginRes = http.post(
            `${API}/auth/login`,
            JSON.stringify({
                email: "k6-shared@test.com",
                password: "password123",
            }),
            {
                headers: { "Content-Type": "application/json" },
            },
        );
        if (loginRes.status === 200) {
            token = JSON.parse(loginRes.body).access_token;
        }
    }

    return { token };
}

// ============================
// 主测试函数（每个 VU 循环执行）
// ============================
export default function (data) {
    const token = data.token;
    if (!token) {
        errorRate.add(1);
        return;
    }

    const headers = authHeaders(token);

    // --- 测试场景1：列表查询（最频繁的操作） ---
    group("查询 Todo 列表", () => {
        const res = http.get(`${API}/todos?page=1&limit=20`, headers);
        listTodosDuration.add(res.timings.duration);

        const success = check(res, {
            "状态码 200": (r) => r.status === 200,
            "响应时间 < 200ms": (r) => r.timings.duration < 200,
        });
        errorRate.add(!success);
    });

    sleep(0.5);

    // --- 测试场景2：创建 Todo ---
    group("创建 Todo", () => {
        const res = http.post(
            `${API}/todos`,
            JSON.stringify({
                title: `k6 压测 Todo ${Date.now()}`,
                description: "这是压测自动创建的 Todo",
                priority: "medium",
            }),
            headers,
        );
        createTodoDuration.add(res.timings.duration);

        const success = check(res, {
            "状态码 201": (r) => r.status === 200 || r.status === 201,
            "响应时间 < 300ms": (r) => r.timings.duration < 300,
        });
        errorRate.add(!success);
    });

    sleep(0.5);

    // --- 测试场景3：健康检查 ---
    group("健康检查", () => {
        const res = http.get(`${API}/health/live`);
        check(res, {
            "状态码 200": (r) => r.status === 200,
        });
    });

    sleep(1);
}
