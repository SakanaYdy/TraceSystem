# 锚点 3: LoginActivity.onCreate

- 生成时间: `2026-01-28 17:31:24`
- 需求/意图: `用户登录`
- 锚点方法: `com.example.smartplanner.user.LoginActivity.onCreate`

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
  n_2a514bdece["LoginActivity.onCreate\nUI | ui_event"]
  class n_2a514bdece ui
  n_6cd4673e98["User.getId\nBusiness"]
  class n_6cd4673e98 business
  n_2a514bdece --> n_480985f61b
  n_2a514bdece --> n_34563be75f
  n_2a514bdece --> n_6cd4673e98
  style n_2a514bdece fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;
```

## 节点索引

| Layer | Tags | Method | Location | Signature |
|-------|------|--------|----------|-----------|
| `Data` | `db` | `com.example.smartplanner.database.DatabaseHelper.DatabaseHelper` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java:97](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97) | `public DatabaseHelper(Context context) {` |
| `Business` | `` | `com.example.smartplanner.model.AiTask.toString` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:74](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74) | `@Override public String toString() {` |
| `UI` | `ui_event` | `com.example.smartplanner.user.LoginActivity.onCreate` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:30](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L30) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| `Business` | `` | `com.example.smartplanner.user.User.getId` | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:17](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L17) | `public int getId() { return id; }` |
