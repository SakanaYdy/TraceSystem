# 锚点 4: ImportExportService.ImportExportService

- 生成时间: `2026-01-28 20:45:53`
- 需求/意图: `导出`
- 锚点方法: `com.example.smartplanner.service.ImportExportService.ImportExportService`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_3bc769b05d["ExportFragment.exportData\nUI"]
  class n_3bc769b05d ui
  n_a8e7722bbd["ExportFragment.shareData\nUI"]
  class n_a8e7722bbd ui
  n_480985f61b["DatabaseHelper.DatabaseHelper\nData | db"]
  class n_480985f61b data
  n_0a09f018db["ImportExportService.ImportExportService\nBusiness"]
  class n_0a09f018db business
  n_3bc769b05d --> n_0a09f018db
  n_a8e7722bbd --> n_0a09f018db
  n_0a09f018db --> n_480985f61b
  style n_0a09f018db fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `` | `com.example.smartplanner.UI.ExportFragment.exportData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\ExportFragment.java:47](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L47) | `private void exportData() {` |
| `UI` | `` | `com.example.smartplanner.UI.ExportFragment.shareData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\ExportFragment.java:70](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) | `private void shareData() {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.DatabaseHelper` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:97](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97) | `public DatabaseHelper(Context context) {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.ImportExportService` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:50](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L50) | `public ImportExportService(Context context) {` |
