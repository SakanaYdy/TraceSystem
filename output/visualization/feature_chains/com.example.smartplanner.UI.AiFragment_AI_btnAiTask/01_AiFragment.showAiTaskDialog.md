# 锚点 1: AiFragment.showAiTaskDialog

- 生成时间: `2026-01-28 20:44:55`
- 需求/意图: `AI`
- 锚点方法: `com.example.smartplanner.UI.AiFragment.showAiTaskDialog`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_704d9946ea["TaskLogGroup.setTitle\nBusiness"]
  class n_704d9946ea business
  n_c1405d615d["AiFragment.showAiTaskDialog\nUI | ui_update,ui_writeback"]
  class n_c1405d615d ui
  n_34563be75f["AiTask.toString\nBusiness"]
  class n_34563be75f business
  n_c1405d615d --> n_704d9946ea
  n_c1405d615d --> n_34563be75f
  style n_c1405d615d fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskLogGroup.setTitle` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java:16](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16) | `public void setTitle(String title) {` |
| `UI` | `ui_update,ui_writeback` | `com.example.smartplanner.UI.AiFragment.showAiTaskDialog` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:78](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78) | `private void showAiTaskDialog() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.toString` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:74](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74) | `@Override public String toString() {` |
