# 风险评估报告 (Risk Report)

- 生成时间: `2026-01-31 21:13:20`
- Target: `d:\nju\源代码解析\SourceCode\test\smartplanner`

## 1. 摘要

| Metric | Value |
|--------|-------|
| Modules | 1 |
| Components | 5 |
| CallGraph Methods | 223 |
| CallGraph Edges | 247 |
| CallGraph Files Total | 34 |
| CallGraph AST Parse Rate | 1.0 |
| CallGraph AST Fail Rate | 0.0 |
| CallGraph Regex Fallback Rate | 0.0 |
| CallGraph Calls Total | 1237 |
| CallGraph Calls Internal | 292 |
| CallGraph Calls External | 945 |
| CallGraph Calls Internal Unresolved | 0 |
| CallGraph Calls Ambiguous | 35 |
| CallGraph Ambiguity Rate (Internal) | 0.1199 |
| CallGraph Resolution Breakdown | arg_count=1, fallback_first=263, qualified=16, same_package=12 |

## 2. Global Risks
(No global risks detected)

## 3. 高风险组件 (Score > 0)

| Score | Module | Component | Type | Source | Reasons |
|-------|--------|-----------|------|--------|---------|
| 2 | `app` | `.user.LoginActivity` | `Activity` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | Exported component (Entry Point) |

## 4. 模块明细

### Module: `app`

- Path: `d:\nju\源代码解析\SourceCode\test\smartplanner\app`
- Permissions: `android.permission.INTERNET`

| Component | Type | Score | Reasons |
|-----------|------|-------|---------|
| `.user.LoginActivity` | `Activity` | 2 | Exported component (Entry Point) |
| `.UI.MainActivity` | `Activity` | 0 |  |
| `.user.RegisterActivity` | `Activity` | 0 |  |
| `.TimerActivity` | `Activity` | 0 |  |
| `androidx.core.content.FileProvider` | `Provider` | 0 |  |

