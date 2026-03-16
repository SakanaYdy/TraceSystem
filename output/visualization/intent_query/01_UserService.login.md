# 锚点 1: UserService.login

- 生成时间: `2026-01-28 17:31:24`
- 需求/意图: `用户登录`
- 锚点方法: `com.example.smartplanner.user.UserService.login`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_2a514bdece["LoginActivity.onCreate\nUI | ui_event"]
  class n_2a514bdece ui
  n_44a5324202["User.User\nBusiness"]
  class n_44a5324202 business
  n_9278bea1ae["User.setEmail\nBusiness"]
  class n_9278bea1ae business
  n_b5919bef52["User.setId\nBusiness"]
  class n_b5919bef52 business
  n_fb3a1278b2["UserService.login\nBusiness"]
  class n_fb3a1278b2 business
  n_2a514bdece --> n_fb3a1278b2
  n_fb3a1278b2 --> n_44a5324202
  n_fb3a1278b2 --> n_9278bea1ae
  n_fb3a1278b2 --> n_b5919bef52
  style n_fb3a1278b2 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `ui_event` | `com.example.smartplanner.user.LoginActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:30](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L30) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| `Business` | `` | `com.example.smartplanner.user.User.User` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:11](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L11) | `public User(String username, String email, String password) {` |
| `Business` | `` | `com.example.smartplanner.user.User.setEmail` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:24](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L24) | `public void setEmail(String email) { this.email = email; }` |
| `Business` | `` | `com.example.smartplanner.user.User.setId` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:18](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L18) | `public void setId(int id) { this.id = id; }` |
| `Business` | `` | `com.example.smartplanner.user.UserService.login` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | `public User login(String email, String password) {` |
