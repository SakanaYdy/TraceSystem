# 锚点 4: UserService.isEmailExists

- 生成时间: `2026-01-28 17:31:24`
- 需求/意图: `用户登录`
- 锚点方法: `com.example.smartplanner.user.UserService.isEmailExists`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_435cf2519d["RegisterActivity.onCreate\nUI | ui_event"]
  class n_435cf2519d ui
  n_90d09f6f54["UserService.isEmailExists\nBusiness"]
  class n_90d09f6f54 business
  n_435cf2519d --> n_90d09f6f54
  style n_90d09f6f54 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `ui_event` | `com.example.smartplanner.user.RegisterActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\RegisterActivity.java:21](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/RegisterActivity.java#L21) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| `Business` | `` | `com.example.smartplanner.user.UserService.isEmailExists` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:52](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L52) | `public boolean isEmailExists(String email) {` |
