# 锚点 5: AiService.getTaskBreakdown

- 生成时间: `2026-01-28 20:44:55`
- 需求/意图: `AI`
- 锚点方法: `com.example.smartplanner.service.AiService.getTaskBreakdown`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_f7820cdff1["AiFragment.AiTaskParserCallback\nUI"]
  class n_f7820cdff1 ui
  n_1ea55a124e["CozeChatRequest.CozeChatRequest\nBusiness"]
  class n_1ea55a124e business
  n_d4324e7ed2["AiService.getTaskBreakdown\nBusiness"]
  class n_d4324e7ed2 business
  n_f7820cdff1 --> n_d4324e7ed2
  n_d4324e7ed2 --> n_1ea55a124e
  style n_d4324e7ed2 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `` | `com.example.smartplanner.UI.AiFragment.AiTaskParserCallback` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java:97](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L97) | `aiService.getTaskBreakdown(currentGoal, new AiTaskParserCallback() {` |
| `Business` | `` | `com.example.smartplanner.model.CozeChatRequest.CozeChatRequest` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\CozeChatRequest.java:9](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L9) | `public CozeChatRequest(String botId, String user, String query) {` |
| `Business` | `` | `com.example.smartplanner.service.AiService.getTaskBreakdown` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\AiService.java:27](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/AiService.java#L27) | `public void getTaskBreakdown(String goal, final AiTaskParserCallback callback) {` |
