# 锚点 5: ImportExportService.exportAllData

- 生成时间: `2026-01-28 20:45:53`
- 需求/意图: `导出`
- 锚点方法: `com.example.smartplanner.service.ImportExportService.exportAllData`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_3bc769b05d["ExportFragment.exportData\nUI"]
  class n_3bc769b05d ui
  n_51d866b782["DatabaseHelper.getLogsBetween\nData | db"]
  class n_51d866b782 data
  n_c6a1cbd527["DatabaseHelper.getTasksBetween\nData | db"]
  class n_c6a1cbd527 data
  n_205bfd7581["ImportExportService.exportAllData\nBusiness"]
  class n_205bfd7581 business
  n_3bc769b05d --> n_205bfd7581
  n_205bfd7581 --> n_51d866b782
  n_205bfd7581 --> n_c6a1cbd527
  style n_205bfd7581 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `` | `com.example.smartplanner.UI.ExportFragment.exportData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\ExportFragment.java:47](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L47) | `private void exportData() {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.getLogsBetween` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:179](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L179) | `public List<Map<String, Object>> getLogsBetween(long startTimeMillis, long endTimeMillis) {` |
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.getTasksBetween` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:139](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L139) | `public List<Map<String, Object>> getTasksBetween(long startTimeMillis, long endTimeMillis) {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.exportAllData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:62](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L62) | `public boolean exportAllData(Date startDate, Date endDate) {` |
