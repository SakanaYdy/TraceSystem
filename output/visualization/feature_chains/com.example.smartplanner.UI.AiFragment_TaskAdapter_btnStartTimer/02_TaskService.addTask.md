# 锚点 2: TaskService.addTask

- 生成时间: `2026-01-28 20:46:58`
- 需求/意图: `任务项：开始`
- 锚点方法: `com.example.smartplanner.service.TaskService.addTask`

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
  n_6faecf3ac3["Task.getCategory\nBusiness"]
  class n_6faecf3ac3 business
  n_b49c00b9bc["TaskService.addTask\nBusiness"]
  class n_b49c00b9bc business
  n_b49c00b9bc --> n_ff6fa3c4a2
  n_b49c00b9bc --> n_ea8b77631e
  n_b49c00b9bc --> n_6faecf3ac3
  style n_b49c00b9bc fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskLogGroup.getTitle` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java:12](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L12) | `public String getTitle() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getDescription` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:35](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35) | `public String getDescription() {` |
| `Business` | `` | `com.example.smartplanner.model.Task.getCategory` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\Task.java:127](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java#L127) | `public String getCategory() { return category; }` |
| `Business` | `` | `com.example.smartplanner.service.TaskService.addTask` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\TaskService.java:22](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/TaskService.java#L22) | `public long addTask(Task task) {` |
