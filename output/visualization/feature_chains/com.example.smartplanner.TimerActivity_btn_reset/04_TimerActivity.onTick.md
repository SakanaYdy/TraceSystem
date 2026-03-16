# 锚点 4: TimerActivity.onTick

- 生成时间: `2026-01-28 19:51:52`
- 需求/意图: `重置`
- 锚点方法: `com.example.smartplanner.TimerActivity.onTick`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_237e0c1e79["TimerActivity.onTick\nUI | ui_event"]
  class n_237e0c1e79 ui
  n_ba6cca9d6f["TimerActivity.updateDisplay\nUI"]
  class n_ba6cca9d6f ui
  n_237e0c1e79 --> n_ba6cca9d6f
  style n_237e0c1e79 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `ui_event` | `com.example.smartplanner.TimerActivity.onTick` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:84](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L84) | `@Override public void onTick(long millisUntilFinished) {` |
| `UI` | `` | `com.example.smartplanner.TimerActivity.updateDisplay` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:154](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | `private void updateDisplay(long millis) {` |
