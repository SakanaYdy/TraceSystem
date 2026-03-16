# 锚点 1: AiFragment.onStartTimerClick

- 生成时间: `2026-01-28 20:46:58`
- 需求/意图: `任务项：开始`
- 锚点方法: `com.example.smartplanner.UI.AiFragment.onStartTimerClick`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_1d962fde74["TaskAdapter.bind\nBusiness"]
  class n_1d962fde74 business
  n_87749b848b["TaskAdapter.onBindViewHolder\nUI | ui_event"]
  class n_87749b848b ui
  n_1a18960dbb["AiFragment.onStartTimerClick\nUI | ui_event"]
  class n_1a18960dbb ui
  n_ea8b77631e["AiTask.getDescription\nBusiness"]
  class n_ea8b77631e business
  n_25dc05f884["AiTask.getDurationMinutes\nBusiness"]
  class n_25dc05f884 business
  n_ddce1dd2b3["AiTask.getId\nBusiness"]
  class n_ddce1dd2b3 business
  n_1d962fde74 --> n_1a18960dbb
  n_87749b848b --> n_1d962fde74
  n_1a18960dbb --> n_ea8b77631e
  n_1a18960dbb --> n_25dc05f884
  n_1a18960dbb --> n_ddce1dd2b3
  style n_1a18960dbb fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskAdapter.bind` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskAdapter.java:96](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) | `public void bind(final AiTask task, final OnTaskItemClickListener listener) {` |
| `UI` | `ui_event` | `com.example.smartplanner.TaskAdapter.onBindViewHolder` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskAdapter.java:69](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69) | `@Override public void onBindViewHolder(@NonNull TaskViewHolder holder, int position) {` |
| `UI` | `ui_event` | `com.example.smartplanner.UI.AiFragment.onStartTimerClick` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:202](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L202) | `@Override public void onStartTimerClick(AiTask task) {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getDescription` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:35](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35) | `public String getDescription() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getDurationMinutes` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:53](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L53) | `public int getDurationMinutes() {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.getId` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L31) | `public String getId() {` |
