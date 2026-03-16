# 无用信息筛除报告 (Unused Info Filter)

- 生成时间: `2026-01-31 21:23:13`
- Target: `d:\nju\源代码解析\SourceCode\test\smartplanner`

## 1. 摘要

| Metric | Value |
|--------|-------|
| CallGraph Methods | 223 |
| CallGraph Edges | 247 |
| Entry Points | 10 |
| Unreachable Methods | 141 |
| Potentially Unused Methods | 82 |
| Potentially Unused Classes | 11 |

## 2. Potentially Unused Classes (Top)

| Class | Methods | Location |
|-------|---------|----------|
| `com.example.smartplanner.model.CozeChatRequest` | 8 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\CozeChatRequest.java:17](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L17) |
| `com.example.smartplanner.service.TaskService` | 7 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\TaskService.java:17](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/TaskService.java#L17) |
| `com.example.smartplanner.LogAdapter` | 3 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\LogAdapter.java:47](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L47) |
| `com.example.smartplanner.TaskLogGroupAdapter` | 3 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroupAdapter.java:46](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L46) |
| `com.example.smartplanner.model.TaskDao` | 3 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskDao.java:19](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskDao.java#L19) |
| `com.example.smartplanner.UI.MainActivity$MainPagerAdapter` | 2 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\MainActivity.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L31) |
| `com.example.smartplanner.model.AiTaskRequest` | 2 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTaskRequest.java:10](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskRequest.java#L10) |
| `com.example.smartplanner.model.AiTaskResponse` | 2 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTaskResponse.java:8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskResponse.java#L8) |
| `com.example.smartplanner.service.TaskBreakdownCallback` | 2 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\TaskBreakdownCallback.java:7](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/TaskBreakdownCallback.java#L7) |
| `com.example.smartplanner.service.AiApi` | 1 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\AiApi.java:15](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/AiApi.java#L15) |
| `com.example.smartplanner.service.ApiClient` | 1 | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ApiClient.java:14](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ApiClient.java#L14) |

## 3. Potentially Unused Methods (Top)

- [LogAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L47)
- [LogAdapter.onBindViewHolder#b2b3f20343](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L32)
- [LogAdapter.onCreateViewHolder#9dd8b3fe3b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L24)
- [TaskAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L74)
- [TaskAdapter.onBindViewHolder#eae509060c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L68)
- [TaskAdapter.onCreateViewHolder#1390710802](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L60)
- [TaskLogGroup.getTimestamp#685632da44](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L20)
- [TaskLogGroupAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L46)
- [TaskLogGroupAdapter.onBindViewHolder#9c8865979b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L37)
- [TaskLogGroupAdapter.onCreateViewHolder#2834aecef8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L29)
- [TimerActivity.onFinish#b29da053c8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L89)
- [TimerActivity.onTick#7e5eb25399](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L83)
- [TimerActivity.saveTaskLog#a747368d77](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L120)
- [AiFragment.confirmEndTaskSession#66347849ee](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L172)
- [AiFragment.onDeleteClick#c1be449bfe](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L253)
- [AiFragment.onEditClick#17a896624e](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L212)
- [AiFragment.onError#62d8c85be5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L107)
- [AiFragment.onStartTimerClick#cefadc2cc0](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L201)
- [AiFragment.onSuccess#663975af3d](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L98)
- [AiFragment.onTaskCheckChanged#3a95e2ddab](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L270)
- [MainActivity$MainPagerAdapter.createFragment#36170ab3a6](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L31)
- [MainActivity$MainPagerAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L42)
- [DatabaseHelper.insertLastTaskSnapshot#816c2ead8c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L130)
- [DatabaseHelper.onUpgrade#013581e182](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L109)
- [AiTaskRequest.getPrompt#44dba96a6c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskRequest.java#L10)
- [AiTaskRequest.setPrompt#7c9f523148](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskRequest.java#L14)
- [AiTaskResponse.getTasks#ba47298a10](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskResponse.java#L8)
- [AiTaskResponse.setTasks#492ef5c019](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskResponse.java#L12)
- [CozeChatRequest.getBot_id#24ee516aa2](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L17)
- [CozeChatRequest.getQuery#d25a8ef3a2](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L33)
- [CozeChatRequest.getUser#71fa25ca41](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L25)
- [CozeChatRequest.isStream#65c56f0308](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L41)
- [CozeChatRequest.setBot_id#40ec9d95b8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L21)
- [CozeChatRequest.setQuery#a0866fd93f](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L37)
- [CozeChatRequest.setStream#63e5956bb2](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L45)
- [CozeChatRequest.setUser#071c79704d](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L29)
- [CozeChatResponse$Message.getContent_type#321642ae23](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L75)
- [CozeChatResponse$Message.setContent#6361a12575](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L71)
- [CozeChatResponse$Message.setContent_type#1dc5d121ee](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L79)
- [CozeChatResponse$Message.setRole#f0344ca39f](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L55)
- [CozeChatResponse.getCode#d85e434857](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L28)
- [CozeChatResponse.getConversation_id#6fadb7a35b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L20)
- [CozeChatResponse.getMsg#7303385781](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L36)
- [CozeChatResponse.setCode#83a7e55369](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L32)
- [CozeChatResponse.setConversation_id#e91c884dcd](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L24)
- [CozeChatResponse.setMessages#3f5c1ee309](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L16)
- [CozeChatResponse.setMsg#cb3c9a5ef3](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L40)
- [Statistics.getDailyCompletionRate#4c7dd6e481](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Statistics.java#L45)
- [Statistics.getSummary#952859df79](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Statistics.java#L50)
- [Task.getCompleteTime#9625f74d4c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java#L109)
- [Task.getDescription#9cb1a1f43d](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java#L96)
- [Task.getId#4281cd98df](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java#L87)
- [Task.getTitle#b5e164d808](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java#L93)
- [Task.setCompleteTime#291e428842](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java#L110)
- [Task.setDeadline#84e929d6f5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java#L101)
- [TaskDao.getTasksByUserId#14adec543d](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskDao.java#L19)
- [TaskDao.insertTask#7578d15e30](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskDao.java#L13)
- [TaskDao.updateTask#b2683bc93a](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskDao.java#L16)
- [TaskLog.getId#5245dd16ce](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L26)
- [TaskLog.setId#e4c3a7421c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L30)

## 4. Unreachable Methods From Entry Points (Top)

- [LogAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L47)
- [LogAdapter.onBindViewHolder#b2b3f20343](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L32)
- [LogAdapter.onCreateViewHolder#9dd8b3fe3b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L24)
- [TaskAdapter$OnTaskItemClickListener.onDeleteClick#d5145ea20e](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L26)
- [TaskAdapter$OnTaskItemClickListener.onEditClick#1fd606a3ac](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L25)
- [TaskAdapter$OnTaskItemClickListener.onStartTimerClick#e663a86c31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L24)
- [TaskAdapter$OnTaskItemClickListener.onTaskCheckChanged#fbdcad942a](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L27)
- [TaskAdapter$TaskViewHolder.bind#397485bcc8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96)
- [TaskAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L74)
- [TaskAdapter.getPosition#9c52825423](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L36)
- [TaskAdapter.onBindViewHolder#eae509060c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L68)
- [TaskAdapter.onCreateViewHolder#1390710802](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L60)
- [TaskLogGroup.getTimestamp#685632da44](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L20)
- [TaskLogGroupAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L46)
- [TaskLogGroupAdapter.onBindViewHolder#9c8865979b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L37)
- [TaskLogGroupAdapter.onCreateViewHolder#2834aecef8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L29)
- [TimerActivity.onFinish#b29da053c8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L89)
- [TimerActivity.onTick#7e5eb25399](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L83)
- [TimerActivity.saveTaskLog#a747368d77](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L120)
- [AiFragment.confirmEndTaskSession#66347849ee](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L172)
- [AiFragment.onDeleteClick#c1be449bfe](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L253)
- [AiFragment.onEditClick#17a896624e](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L212)
- [AiFragment.onError#62d8c85be5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L107)
- [AiFragment.onStartTimerClick#cefadc2cc0](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L201)
- [AiFragment.onSuccess#663975af3d](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L98)
- [AiFragment.onTaskCheckChanged#3a95e2ddab](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L270)
- [MainActivity$MainPagerAdapter.createFragment#36170ab3a6](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L31)
- [MainActivity$MainPagerAdapter.getItemCount#434f5ee2bf](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L42)
- [DatabaseHelper.insertLastTaskSnapshot#816c2ead8c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L130)
- [DatabaseHelper.onUpgrade#013581e182](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L109)
- [AiTask.getId#cfa93b54d1](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L31)
- [AiTask.setDescription#e04cf8469c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L39)
- [AiTask.setDurationMinutes#e90a401e74](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L57)
- [AiTaskRequest.getPrompt#44dba96a6c](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskRequest.java#L10)
- [AiTaskRequest.setPrompt#7c9f523148](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskRequest.java#L14)
- [AiTaskResponse.getTasks#ba47298a10](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskResponse.java#L8)
- [AiTaskResponse.setTasks#492ef5c019](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskResponse.java#L12)
- [CozeChatRequest.getBot_id#24ee516aa2](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L17)
- [CozeChatRequest.getQuery#d25a8ef3a2](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L33)
- [CozeChatRequest.getUser#71fa25ca41](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L25)
- [CozeChatRequest.isStream#65c56f0308](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L41)
- [CozeChatRequest.setBot_id#40ec9d95b8](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L21)
- [CozeChatRequest.setQuery#a0866fd93f](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L37)
- [CozeChatRequest.setStream#63e5956bb2](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L45)
- [CozeChatRequest.setUser#071c79704d](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java#L29)
- [CozeChatResponse$Message.getContent_type#321642ae23](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L75)
- [CozeChatResponse$Message.setContent#6361a12575](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L71)
- [CozeChatResponse$Message.setContent_type#1dc5d121ee](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L79)
- [CozeChatResponse$Message.setRole#f0344ca39f](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L55)
- [CozeChatResponse.getCode#d85e434857](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L28)
- [CozeChatResponse.getConversation_id#6fadb7a35b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L20)
- [CozeChatResponse.getMsg#7303385781](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L36)
- [CozeChatResponse.setCode#83a7e55369](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L32)
- [CozeChatResponse.setConversation_id#e91c884dcd](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L24)
- [CozeChatResponse.setMessages#3f5c1ee309](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L16)
- [CozeChatResponse.setMsg#cb3c9a5ef3](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L40)
- [Statistics.getCategoryDistribution#63a9771e30](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Statistics.java#L40)
- [Statistics.getCompletedTasks#71fdc1bdd4](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Statistics.java#L28)
- [Statistics.getCompletionRate#82425ab1b2](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Statistics.java#L34)
- [Statistics.getDailyCompletionRate#4c7dd6e481](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Statistics.java#L45)

## 5. File Summary (Top)

| File | Total | Potentially Unused | Ratio |
|------|-------|-------------------|-------|
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\CozeChatRequest.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatRequest.java) | 8 | 8 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\TaskService.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/TaskService.java) | 7 | 7 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\LogAdapter.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java) | 3 | 3 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskDao.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskDao.java) | 3 | 3 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTaskRequest.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskRequest.java) | 2 | 2 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTaskResponse.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTaskResponse.java) | 2 | 2 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\TaskBreakdownCallback.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/TaskBreakdownCallback.java) | 2 | 2 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\AiApi.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/AiApi.java) | 1 | 1 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ApiClient.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ApiClient.java) | 1 | 1 | 1.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroupAdapter.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java) | 4 | 3 | 0.75 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\CozeChatResponse.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java) | 16 | 11 | 0.6875 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\MainActivity.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java) | 3 | 2 | 0.6667 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\AiFragment.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java) | 12 | 7 | 0.5833 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ShareService.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ShareService.java) | 10 | 5 | 0.5 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\AiService.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/AiService.java) | 4 | 2 | 0.5 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskLogDao.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLogDao.java) | 2 | 1 | 0.5 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\StatisticsService.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/StatisticsService.java) | 2 | 1 | 0.5 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\database\DatabaseHelper.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java) | 6 | 2 | 0.3333 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java) | 10 | 3 | 0.3 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskAdapter.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java) | 11 | 3 | 0.2727 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java) | 5 | 1 | 0.2 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\Task.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Task.java) | 31 | 6 | 0.1935 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TaskLogGroup.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java) | 6 | 1 | 0.1667 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskLog.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java) | 14 | 2 | 0.1429 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\ImportExportService.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java) | 9 | 1 | 0.1111 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\Statistics.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/Statistics.java) | 20 | 2 | 0.1 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\ExportFragment.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java) | 3 | 0 | 0.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\UI\LogFragment.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java) | 2 | 0 | 0.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java) | 8 | 0 | 0.0 |
| [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\service\AiTaskParserCallback.java](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/AiTaskParserCallback.java) | 2 | 0 | 0.0 |

