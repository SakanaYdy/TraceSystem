# 锚点 3: AiFragment.endCurrentTaskSession

- 生成时间: `2026-01-28 20:44:55`
- 需求/意图: `AI`
- 锚点方法: `com.example.smartplanner.UI.AiFragment.endCurrentTaskSession`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_df64d3c266["TaskAdapter.getTasks\nBusiness"]
  class n_df64d3c266 business
  n_cadcc93106["AiFragment.confirmEndTaskSession\nData | storage"]
  class n_cadcc93106 data
  n_cd8cb7c46a["AiFragment.endCurrentTaskSession\nData | storage"]
  class n_cd8cb7c46a data
  n_ea8b77631e["AiTask.getDescription\nBusiness"]
  class n_ea8b77631e business
  n_25dc05f884["AiTask.getDurationMinutes\nBusiness"]
  class n_25dc05f884 business
  n_bb31ef56f9["LogService.saveTasksSnapshot\nBusiness"]
  class n_bb31ef56f9 business
  n_df64d3c266 --> n_ea8b77631e
  n_cadcc93106 --> n_cd8cb7c46a
  n_cd8cb7c46a --> n_df64d3c266
  n_cd8cb7c46a --> n_bb31ef56f9
  n_bb31ef56f9 --> n_ea8b77631e
  n_bb31ef56f9 --> n_25dc05f884
  style n_cd8cb7c46a fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskAdapter.getTasks` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskAdapter.java:50](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L50) | `public List<AiTask> getTasks() {` |
| `Data` | `storage` | `com.example.smartplanner.UI.AiFragment.confirmEndTaskSession` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:172](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L172) | `private void confirmEndTaskSession() {` |
| `Data` | `storage` | `com.example.smartplanner.UI.AiFragment.endCurrentTaskSession` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:181](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L181) | `private void endCurrentTaskSession() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getDescription` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:35](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35) | `public String getDescription() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getDurationMinutes` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:53](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L53) | `public int getDurationMinutes() {` |
| `Business` | `` | `com.example.smartplanner.service.LogService.saveTasksSnapshot` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\LogService.java:36](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/LogService.java#L36) | `public void saveTasksSnapshot(String title, List<AiTask> tasks) {` |
