# 锚点 1: LogFragment.loadLogs

- 生成时间: `2026-01-28 20:47:15`
- 需求/意图: `日志分组：查看详情`
- 锚点方法: `com.example.smartplanner.UI.LogFragment.loadLogs`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_e5c965f094["LogAdapter.LogAdapter\nBusiness"]
  class n_e5c965f094 business
  n_8938e97087["TaskLogGroup.getSubTasks\nBusiness"]
  class n_8938e97087 business
  n_ff6fa3c4a2["TaskLogGroup.getTitle\nBusiness"]
  class n_ff6fa3c4a2 business
  n_df5bfbcf84["LogFragment.loadLogs\nUI"]
  class n_df5bfbcf84 ui
  n_df5bfbcf84 --> n_e5c965f094
  n_df5bfbcf84 --> n_8938e97087
  n_df5bfbcf84 --> n_ff6fa3c4a2
  style n_df5bfbcf84 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.LogAdapter.LogAdapter` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\LogAdapter.java:20](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L20) | `public LogAdapter(List<AiTask> logs) {` |
| `Business` | `` | `com.example.smartplanner.TaskLogGroup.getSubTasks` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L28) | `public List<AiTask> getSubTasks() {` |
| `Business` | `` | `com.example.smartplanner.TaskLogGroup.getTitle` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java:12](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L12) | `public String getTitle() {` |
| `UI` | `` | `com.example.smartplanner.UI.LogFragment.loadLogs` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\LogFragment.java:41](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41) | `private void loadLogs() {` |
