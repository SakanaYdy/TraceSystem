# 锚点 1: UserService.register

- 生成时间: `2026-01-28 20:43:58`
- 需求/意图: `注册`
- 锚点方法: `com.example.smartplanner.user.UserService.register`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_435cf2519d["RegisterActivity.onCreate\nUI | ui_event"]
  class n_435cf2519d ui
  n_4b7c66f550["User.getEmail\nBusiness"]
  class n_4b7c66f550 business
  n_4e8f49c3b3["User.getPassword\nBusiness | auth"]
  class n_4e8f49c3b3 business
  n_c07c1411be["User.getUsername\nBusiness"]
  class n_c07c1411be business
  n_964a6d7873["UserService.register\nBusiness"]
  class n_964a6d7873 business
  n_435cf2519d --> n_964a6d7873
  n_964a6d7873 --> n_4b7c66f550
  n_964a6d7873 --> n_4e8f49c3b3
  n_964a6d7873 --> n_c07c1411be
  style n_964a6d7873 fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `UI` | `ui_event` | `com.example.smartplanner.user.RegisterActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\RegisterActivity.java:21](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/RegisterActivity.java#L21) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| `Business` | `` | `com.example.smartplanner.user.User.getEmail` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:23](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L23) | `public String getEmail() { return email; }` |
| `Business` | `auth` | `com.example.smartplanner.user.User.getPassword` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:26](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L26) | `public String getPassword() { return password; }` |
| `Business` | `` | `com.example.smartplanner.user.User.getUsername` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:20](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L20) | `public String getUsername() { return username; }` |
| `Business` | `` | `com.example.smartplanner.user.UserService.register` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:19](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19) | `public boolean register(User user) {` |
