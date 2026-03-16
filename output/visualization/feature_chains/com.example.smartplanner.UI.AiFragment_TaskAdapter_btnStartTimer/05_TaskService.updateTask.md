# 锚点 5: TaskService.updateTask

- 生成时间: `2026-01-28 20:46:58`
- 需求/意图: `任务项：开始`
- 锚点方法: `com.example.smartplanner.service.TaskService.updateTask`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_ff6fa3c4a2["TaskLogGroup.getTitle\nBusiness"]
  class n_ff6fa3c4a2 business
  n_ea8b77631e["AiTask.getDescription\nBusiness"]
  class n_ea8b77631e business
  n_ddce1dd2b3["AiTask.getId\nBusiness"]
  class n_ddce1dd2b3 business
  n_38210b787b["TaskService.updateTask\nBusiness"]
  class n_38210b787b business
  n_38210b787b --> n_ff6fa3c4a2
  n_38210b787b --> n_ea8b77631e
  n_38210b787b --> n_ddce1dd2b3
  style n_38210b787b fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskLogGroup.getTitle` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java:12](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L12) | `public String getTitle() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getDescription` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:35](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35) | `public String getDescription() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getId` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L31) | `public String getId() {` |
| `Business` | `` | `com.example.smartplanner.service.TaskService.updateTask` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\TaskService.java:181](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/TaskService.java#L181) | `public boolean updateTask(Task task) {` |
