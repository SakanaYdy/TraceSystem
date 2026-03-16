# 锚点 3: TimerActivity.onFinish

- 生成时间: `2026-01-28 19:51:52`
- 需求/意图: `重置`
- 锚点方法: `com.example.smartplanner.TimerActivity.onFinish`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_ebcb395e1f["TimerActivity.onFinish\nUI | ui_event,ui_navigation,ui_writeback"]
  class n_ebcb395e1f ui
  n_ba6cca9d6f["TimerActivity.updateDisplay\nUI"]
  class n_ba6cca9d6f ui
  n_480985f61b["DatabaseHelper.DatabaseHelper\nData | db"]
  class n_480985f61b data
  n_2d67802b34["DatabaseHelper.insertTaskLog\nData | db"]
  class n_2d67802b34 data
  n_ebcb395e1f --> n_ba6cca9d6f
  n_ebcb395e1f --> n_480985f61b
  n_ebcb395e1f --> n_2d67802b34
  style n_ebcb395e1f fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `ui_event,ui_navigation,ui_writeback` | `com.example.smartplanner.TimerActivity.onFinish` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:90](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L90) | `@Override public void onFinish() {` |
| `UI` | `` | `com.example.smartplanner.TimerActivity.updateDisplay` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:154](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | `private void updateDisplay(long millis) {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.DatabaseHelper` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:97](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97) | `public DatabaseHelper(Context context) {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.insertTaskLog` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:117](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L117) | `public long insertTaskLog(TaskLog log) {` |
