# 锚点 1: MainActivity.onCreate

- 生成时间: `2026-01-28 19:59:26`
- 需求/意图: `登录`
- 锚点方法: `com.example.smartplanner.UI.MainActivity.onCreate`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_8748ab2f45["MainActivity.MainPagerAdapter\nUI"]
  class n_8748ab2f45 ui
  n_e13714fedf["MainActivity.onCreate\nUI | ui_event"]
  class n_e13714fedf ui
  n_e13714fedf --> n_8748ab2f45
  style n_e13714fedf fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `` | `com.example.smartplanner.UI.MainActivity.MainPagerAdapter` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\MainActivity.java:27](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L27) | `public MainPagerAdapter(@NonNull AppCompatActivity activity) {` |
| `UI` | `ui_event` | `com.example.smartplanner.UI.MainActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\MainActivity.java:18](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L18) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
