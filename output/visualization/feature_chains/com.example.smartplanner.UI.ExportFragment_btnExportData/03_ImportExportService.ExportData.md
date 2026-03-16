# 锚点 3: ImportExportService.ExportData

- 生成时间: `2026-01-28 20:45:53`
- 需求/意图: `导出`
- 锚点方法: `com.example.smartplanner.service.ImportExportService.ExportData`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_a8e7722bbd["ExportFragment.shareData\nUI"]
  class n_a8e7722bbd ui
  n_2950a4e8f0["ImportExportService.ExportData\nBusiness"]
  class n_2950a4e8f0 business
  n_cf91c9fb47["ImportExportService.exportAndShareAllFormats\nBusiness"]
  class n_cf91c9fb47 business
  n_a8e7722bbd --> n_cf91c9fb47
  n_cf91c9fb47 --> n_2950a4e8f0
  style n_2950a4e8f0 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `` | `com.example.smartplanner.UI.ExportFragment.shareData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\ExportFragment.java:70](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) | `private void shareData() {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.ExportData` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:41](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L41) | `public ExportData(Date startDate, Date endDate, List<Map<String, Object>> tasks, List<Map<String, Object>> logs) {` |
| `Business` | `` | `com.example.smartplanner.service.ImportExportService.exportAndShareAllFormats` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java:88](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L88) | `public List<File> exportAndShareAllFormats(Date startDate, Date endDate) {` |
