# 锚点 2: ExportFragment.exportData

- 生成时间: `2026-01-28 20:45:53`
- 需求/意图: `导出`
- 锚点方法: `com.example.smartplanner.UI.ExportFragment.exportData`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_704d9946ea["TaskLogGroup.setTitle\nBusiness"]
  class n_704d9946ea business
  n_3bc769b05d["ExportFragment.exportData\nUI"]
  class n_3bc769b05d ui
  n_480985f61b["DatabaseHelper.DatabaseHelper\nData | db"]
  class n_480985f61b data
  n_51d866b782["DatabaseHelper.getLogsBetween\nData | db"]
  class n_51d866b782 data
  n_0a09f018db["ImportExportService.ImportExportService\nBusiness"]
  class n_0a09f018db business
  n_205bfd7581["ImportExportService.exportAllData\nBusiness"]
  class n_205bfd7581 business
  n_3bc769b05d --> n_704d9946ea
  n_3bc769b05d --> n_0a09f018db
  n_3bc769b05d --> n_205bfd7581
  n_0a09f018db --> n_480985f61b
  n_205bfd7581 --> n_51d866b782
  style n_3bc769b05d fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Business` | `` | `com.example.smartplanner.TaskLogGroup.setTitle` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java:16](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16) | `public void setTitle(String title) {` |
| `UI` | `` | `com.example.smartplanner.UI.ExportFragment.exportData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\ExportFragment.java:47](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L47) | `private void exportData() {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.DatabaseHelper` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:97](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97) | `public DatabaseHelper(Context context) {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.getLogsBetween` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:179](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L179) | `public List<Map<String, Object>> getLogsBetween(long startTimeMillis, long endTimeMillis) {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.ImportExportService` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:50](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L50) | `public ImportExportService(Context context) {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.exportAllData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:62](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L62) | `public boolean exportAllData(Date startDate, Date endDate) {` |
