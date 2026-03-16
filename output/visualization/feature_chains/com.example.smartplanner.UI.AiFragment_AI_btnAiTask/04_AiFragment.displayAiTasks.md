# 锚点 4: AiFragment.displayAiTasks

- 生成时间: `2026-01-28 20:44:55`
- 需求/意图: `AI`
- 锚点方法: `com.example.smartplanner.UI.AiFragment.displayAiTasks`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_400136925f["TaskAdapter.setTasks\nBusiness"]
  class n_400136925f business
  n_7afe74007f["AiFragment.displayAiTasks\nUI"]
  class n_7afe74007f ui
  n_03f0e9ec0b["AiFragment.onSuccess\nUI | ui_event"]
  class n_03f0e9ec0b ui
  n_c85cd6dedc["AiTask.AiTask\nBusiness"]
  class n_c85cd6dedc business
  n_34563be75f["AiTask.toString\nBusiness"]
  class n_34563be75f business
  n_8e32c70058["AiService.onResponse\nData | ui_event,network"]
  class n_8e32c70058 data
  n_f8c3c1c737["AiService.parseContent\nBusiness"]
  class n_f8c3c1c737 business
  n_400136925f --> n_c85cd6dedc
  n_7afe74007f --> n_400136925f
  n_03f0e9ec0b --> n_7afe74007f
  n_c85cd6dedc --> n_34563be75f
  n_8e32c70058 --> n_f8c3c1c737
  n_f8c3c1c737 --> n_03f0e9ec0b
  style n_7afe74007f fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskAdapter.setTasks` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskAdapter.java:40](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L40) | `public void setTasks(List<AiTask> newTasks) {` |
| `UI` | `` | `com.example.smartplanner.UI.AiFragment.displayAiTasks` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:128](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L128) | `private void displayAiTasks(String introduction, List<AiTask> subTasks) {` |
| `UI` | `ui_event` | `com.example.smartplanner.UI.AiFragment.onSuccess` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:99](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L99) | `@Override public void onSuccess(String introduction, List<AiTask> subTasks) {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.AiTask` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:45](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L45) | `public AiTask(String title, String description, int durationMinutes) {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.toString` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:74](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74) | `@Override public String toString() {` |
| `Data` | `ui_event,network` | `com.example.smartplanner.service.AiService.onResponse` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\AiService.java:33](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/AiService.java#L33) | `@Override public void onResponse(Call<CozeChatResponse> call, Response<CozeChatResponse> response) {` |
| `Business` | `` | `com.example.smartplanner.service.AiService.parseContent` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\AiService.java:57](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/AiService.java#L57) | `private void parseContent(String content, final AiTaskParserCallback callback) {` |
