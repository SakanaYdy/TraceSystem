# 锚点 2: AiFragment.showAddSubTaskDialog

- 生成时间: `2026-01-28 20:44:55`
- 需求/意图: `AI`
- 锚点方法: `com.example.smartplanner.UI.AiFragment.showAddSubTaskDialog`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_df64d3c266["TaskAdapter.getTasks\nBusiness"]
  class n_df64d3c266 business
  n_704d9946ea["TaskLogGroup.setTitle\nBusiness"]
  class n_704d9946ea business
  n_5d59b7c51f["AiFragment.showAddSubTaskDialog\nUI | ui_update,ui_writeback"]
  class n_5d59b7c51f ui
  n_ea8b77631e["AiTask.getDescription\nBusiness"]
  class n_ea8b77631e business
  n_34563be75f["AiTask.toString\nBusiness"]
  class n_34563be75f business
  n_df64d3c266 --> n_ea8b77631e
  n_5d59b7c51f --> n_df64d3c266
  n_5d59b7c51f --> n_704d9946ea
  n_5d59b7c51f --> n_34563be75f
  style n_5d59b7c51f fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskAdapter.getTasks` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskAdapter.java:50](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L50) | `public List<AiTask> getTasks() {` |
| `Business` | `` | `com.example.smartplanner.TaskLogGroup.setTitle` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java:16](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16) | `public void setTitle(String title) {` |
| `UI` | `ui_update,ui_writeback` | `com.example.smartplanner.UI.AiFragment.showAddSubTaskDialog` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:135](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L135) | `private void showAddSubTaskDialog() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getDescription` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:35](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35) | `public String getDescription() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.toString` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:74](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74) | `@Override public String toString() {` |
