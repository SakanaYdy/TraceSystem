# 锚点 2: RegisterActivity.onCreate

- 生成时间: `2026-01-28 20:43:58`
- 需求/意图: `注册`
- 锚点方法: `com.example.smartplanner.user.RegisterActivity.onCreate`

## Mermaid 图

```mermaid
flowchart TD
  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;
  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;
  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;
  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;
  n_480985f61b["DatabaseHelper.DatabaseHelper\nData | db"]
  class n_480985f61b data
  n_34563be75f["AiTask.toString\nBusiness"]
  class n_34563be75f business
  n_435cf2519d["RegisterActivity.onCreate\nUI | ui_event"]
  class n_435cf2519d ui
  n_44a5324202["User.User\nBusiness"]
  class n_44a5324202 business
  n_435cf2519d --> n_480985f61b
  n_435cf2519d --> n_34563be75f
  n_435cf2519d --> n_44a5324202
  style n_435cf2519d fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.DatabaseHelper` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:97](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97) | `public DatabaseHelper(Context context) {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.toString` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:74](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74) | `@Override public String toString() {` |
| `UI` | `ui_event` | `com.example.smartplanner.user.RegisterActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\RegisterActivity.java:21](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/RegisterActivity.java#L21) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| `Business` | `` | `com.example.smartplanner.user.User.User` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:11](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L11) | `public User(String username, String email, String password) {` |
