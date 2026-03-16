# 锚点 1: ExportFragment.shareData

- 生成时间: `2026-01-28 20:45:53`
- 需求/意图: `导出`
- 锚点方法: `com.example.smartplanner.UI.ExportFragment.shareData`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_a8e7722bbd["ExportFragment.shareData\nUI"]
  class n_a8e7722bbd ui
  n_480985f61b["DatabaseHelper.DatabaseHelper\nData | db"]
  class n_480985f61b data
  n_51d866b782["DatabaseHelper.getLogsBetween\nData | db"]
  class n_51d866b782 data
  n_e4af1176f0["CozeChatResponse.setType\nBusiness"]
  class n_e4af1176f0 business
  n_0a09f018db["ImportExportService.ImportExportService\nBusiness"]
  class n_0a09f018db business
  n_cf91c9fb47["ImportExportService.exportAndShareAllFormats\nBusiness"]
  class n_cf91c9fb47 business
  n_a8e7722bbd --> n_e4af1176f0
  n_a8e7722bbd --> n_0a09f018db
  n_a8e7722bbd --> n_cf91c9fb47
  n_0a09f018db --> n_480985f61b
  n_cf91c9fb47 --> n_51d866b782
  style n_a8e7722bbd fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `` | `com.example.smartplanner.UI.ExportFragment.shareData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\ExportFragment.java:70](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) | `private void shareData() {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.DatabaseHelper` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:97](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97) | `public DatabaseHelper(Context context) {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.getLogsBetween` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:179](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L179) | `public List<Map<String, Object>> getLogsBetween(long startTimeMillis, long endTimeMillis) {` |
| `Business` | `` | `com.example.smartplanner.model.CozeChatResponse.setType` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\CozeChatResponse.java:63](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L63) | `public void setType(String type) {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.ImportExportService` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:50](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L50) | `public ImportExportService(Context context) {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.exportAndShareAllFormats` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:88](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L88) | `public List<File> exportAndShareAllFormats(Date startDate, Date endDate) {` |
