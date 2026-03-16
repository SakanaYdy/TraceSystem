# 锚点 5: TimerActivity.resetTimer

- 生成时间: `2026-01-28 19:51:52`
- 需求/意图: `重置`
- 锚点方法: `com.example.smartplanner.TimerActivity.resetTimer`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_063a77a5b7["TimerActivity.onCreate\nUI | ui_event"]
  class n_063a77a5b7 ui
  n_68a20518ca["TimerActivity.resetTimer\nUI"]
  class n_68a20518ca ui
  n_ba6cca9d6f["TimerActivity.updateDisplay\nUI"]
  class n_ba6cca9d6f ui
  n_063a77a5b7 --> n_68a20518ca
  n_68a20518ca --> n_ba6cca9d6f
  style n_68a20518ca fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `ui_event` | `com.example.smartplanner.TimerActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| `UI` | `` | `com.example.smartplanner.TimerActivity.resetTimer` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:140](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L140) | `private void resetTimer() {` |
| `UI` | `` | `com.example.smartplanner.TimerActivity.updateDisplay` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:154](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | `private void updateDisplay(long millis) {` |
