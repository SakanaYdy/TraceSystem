# 锚点 2: LoginActivity.setupEmailAutocomplete

- 生成时间: `2026-01-28 17:31:24`
- 需求/意图: `用户登录`
- 锚点方法: `com.example.smartplanner.user.LoginActivity.setupEmailAutocomplete`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_2a514bdece["LoginActivity.onCreate\nUI | ui_event"]
  class n_2a514bdece ui
  n_21513ea308["LoginActivity.setupEmailAutocomplete\nUI"]
  class n_21513ea308 ui
  n_4d4098f3d5["UserService.getAllEmails\nBusiness"]
  class n_4d4098f3d5 business
  n_2a514bdece --> n_21513ea308
  n_21513ea308 --> n_4d4098f3d5
  style n_21513ea308 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `ui_event` | `com.example.smartplanner.user.LoginActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:30](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L30) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| `UI` | `` | `com.example.smartplanner.user.LoginActivity.setupEmailAutocomplete` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:79](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L79) | `private void setupEmailAutocomplete() {` |
| `Business` | `` | `com.example.smartplanner.user.UserService.getAllEmails` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:67](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L67) | `public List<String> getAllEmails() {` |
