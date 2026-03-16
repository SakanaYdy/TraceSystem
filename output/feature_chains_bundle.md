# 用户需求链汇总报告 (Bundled Feature Chains)

- 生成时间: `2026-01-28 20:55:38`
- Target: `d:\nju\源代码解析\SourceCode\test\smartplanner`
- Features: `14`
- LLM: `off`

## 目录

- 1. `开始`（TimerActivity.pauseTimer）
- 2. `重置`（TimerActivity.resetTimer）
- 3. `AI`（AiFragment.showAiTaskDialog）
- 4. `任务项：删除`（AiFragment.onDeleteClick）
- 5. `任务项：勾选完成`（AiFragment.onTaskCheckChanged）
- 6. `任务项：开始`（AiFragment.onStartTimerClick）
- 7. `任务项：编辑`（AiFragment.onEditClick）
- 8. `添加子任务`（AiFragment.showAiTaskDialog）
- 9. `结束本次任务`（AiFragment.showAiTaskDialog）
- 10. `分享数据`（ExportFragment.shareData）
- 11. `导出`（ExportFragment.shareData）
- 12. `日志分组：查看详情`（LogFragment.loadLogs）
- 13. `登录`（UserService.login）
- 14. `注册`（UserService.register）

## 1. 开始

- Screen: `com.example.smartplanner.TimerActivity`
- UI: [activity_timer.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/activity_timer.xml) / `btn_start_pause` / `开始`

- 触发锚点: [com.example.smartplanner.TimerActivity.pauseTimer](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L134)
- 签名: `private void pauseTimer() {`

### 上游触发链（静态推断）

- [TimerActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L29) -> [TimerActivity.pauseTimer](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L134)

### 分层概览

- 上游：
  - entry=`TimerActivity.onCreate` ui_event=`TimerActivity.onCreate` 分层=`UI`

---
## 2. 重置

- Screen: `com.example.smartplanner.TimerActivity`
- UI: [activity_timer.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/activity_timer.xml) / `btn_reset` / `重置`

- 触发锚点: [com.example.smartplanner.TimerActivity.resetTimer](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L140)
- 签名: `private void resetTimer() {`

### 上游触发链（静态推断）

- [TimerActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L29) -> [TimerActivity.resetTimer](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L140)

### 下游执行链（静态推断）

- [TimerActivity.resetTimer](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L140) -> [TimerActivity.updateDisplay](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154)

### 分层概览

- 上游：
  - entry=`TimerActivity.onCreate` ui_event=`TimerActivity.onCreate` 分层=`UI`
- 下游：
  - exit=`TimerActivity.updateDisplay` 分层=`UI`

---
## 3. AI

- Screen: `com.example.smartplanner.UI.AiFragment`
- UI: [fragment_ai.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/fragment_ai.xml) / `btnAiTask` / `AI任务拆分`

- 触发锚点: [com.example.smartplanner.UI.AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78)
- 签名: `private void showAiTaskDialog() {`

### 下游执行链（静态推断）

- [AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78) -> [TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)
- [AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78) -> [AiTask.toString](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74)

### 分层概览

- 下游：
  - exit=`TaskLogGroup.setTitle` 分层=`UI,Business`
  - exit=`AiTask.toString` 分层=`UI,Business`

---
## 4. 任务项：删除

- Screen: `com.example.smartplanner.UI.AiFragment`
- UI: [task_item.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/task_item.xml) / `btnDelete` / `删除`

- 触发锚点: [com.example.smartplanner.UI.AiFragment.onDeleteClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L254)
- 签名: `@Override public void onDeleteClick(AiTask task) {`

### 上游触发链（静态推断）

- [TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69) -> [TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onDeleteClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L254)

### 下游执行链（静态推断）

- [AiFragment.onDeleteClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L254) -> [TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)
- [AiFragment.onDeleteClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L254) -> [TaskAdapter.getTasks](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L50) -> [AiTask.getDescription](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35)
- [AiFragment.onDeleteClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L254) -> [TaskAdapter.setTasks](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L40) -> [AiTask.AiTask](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L45) -> [AiTask.toString](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74)

### 分层概览

- 上游：
  - entry=`TaskAdapter.onBindViewHolder` ui_event=`TaskAdapter.onBindViewHolder` 分层=`UI,Business,UI`
- 下游：
  - exit=`TaskLogGroup.setTitle` 分层=`UI,Business`
  - exit=`AiTask.getDescription` 分层=`UI,Business`

---
## 5. 任务项：勾选完成

- Screen: `com.example.smartplanner.UI.AiFragment`
- UI: [task_item.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/task_item.xml) / `cbTask` / ``

- 触发锚点: [com.example.smartplanner.UI.AiFragment.onTaskCheckChanged](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L271)
- 签名: `@Override public void onTaskCheckChanged(AiTask task, boolean isChecked) {`

### 上游触发链（静态推断）

- [TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69) -> [TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onTaskCheckChanged](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L271)

### 下游执行链（静态推断）

- [AiFragment.onTaskCheckChanged](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L271) -> [AiTask.setCompleted](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L69)

### 分层概览

- 上游：
  - entry=`TaskAdapter.onBindViewHolder` ui_event=`TaskAdapter.onBindViewHolder` 分层=`UI,Business,UI`
- 下游：
  - exit=`AiTask.setCompleted` 分层=`UI,Business`

---
## 6. 任务项：开始

- Screen: `com.example.smartplanner.UI.AiFragment`
- UI: [task_item.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/task_item.xml) / `btnStartTimer` / `开始`

- 触发锚点: [com.example.smartplanner.UI.AiFragment.onStartTimerClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L202)
- 签名: `@Override public void onStartTimerClick(AiTask task) {`

### 上游触发链（静态推断）

- [TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69) -> [TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onStartTimerClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L202)

### 下游执行链（静态推断）

- [AiFragment.onStartTimerClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L202) -> [AiTask.getDescription](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35)
- [AiFragment.onStartTimerClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L202) -> [AiTask.getDurationMinutes](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L53)
- [AiFragment.onStartTimerClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L202) -> [AiTask.getId](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L31)

### 分层概览

- 上游：
  - entry=`TaskAdapter.onBindViewHolder` ui_event=`TaskAdapter.onBindViewHolder` 分层=`UI,Business,UI`
- 下游：
  - exit=`AiTask.getDescription` 分层=`UI,Business`
  - exit=`AiTask.getDurationMinutes` 分层=`UI,Business`

---
## 7. 任务项：编辑

- Screen: `com.example.smartplanner.UI.AiFragment`
- UI: [task_item.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/task_item.xml) / `btnEdit` / `编辑`

- 触发锚点: [com.example.smartplanner.UI.AiFragment.onEditClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L213)
- 签名: `@Override public void onEditClick(AiTask task) {`

### 上游触发链（静态推断）

- [TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69) -> [TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onEditClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L213)

### 下游执行链（静态推断）

- [AiFragment.onEditClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L213) -> [TaskAdapter.getPosition](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L36)
- [AiFragment.onEditClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L213) -> [TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)
- [AiFragment.onEditClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L213) -> [AiTask.getDescription](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35)

### 分层概览

- 上游：
  - entry=`TaskAdapter.onBindViewHolder` ui_event=`TaskAdapter.onBindViewHolder` 分层=`UI,Business,UI`
- 下游：
  - exit=`TaskAdapter.getPosition` 分层=`UI,Business`
  - exit=`TaskLogGroup.setTitle` 分层=`UI,Business`

---
## 8. 添加子任务

- Screen: `com.example.smartplanner.UI.AiFragment`
- UI: [fragment_ai.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/fragment_ai.xml) / `btnAddSubTask` / `添加子任务`

- 触发锚点: [com.example.smartplanner.UI.AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78)
- 签名: `private void showAiTaskDialog() {`

### 下游执行链（静态推断）

- [AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78) -> [TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)
- [AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78) -> [AiTask.toString](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74)

### 分层概览

- 下游：
  - exit=`TaskLogGroup.setTitle` 分层=`UI,Business`
  - exit=`AiTask.toString` 分层=`UI,Business`

---
## 9. 结束本次任务

- Screen: `com.example.smartplanner.UI.AiFragment`
- UI: [fragment_ai.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/fragment_ai.xml) / `btnEndTaskSession` / `结束本次任务`

- 触发锚点: [com.example.smartplanner.UI.AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78)
- 签名: `private void showAiTaskDialog() {`

### 下游执行链（静态推断）

- [AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78) -> [TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)
- [AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78) -> [AiTask.toString](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L74)

### 分层概览

- 下游：
  - exit=`TaskLogGroup.setTitle` 分层=`UI,Business`
  - exit=`AiTask.toString` 分层=`UI,Business`

---
## 10. 分享数据

- Screen: `com.example.smartplanner.UI.ExportFragment`
- UI: [fragment_export.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/fragment_export.xml) / `btnShareData` / `分享数据`

- 触发锚点: [com.example.smartplanner.UI.ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70)
- 签名: `private void shareData() {`

### 下游执行链（静态推断）

- [ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) -> [CozeChatResponse.setType](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L63)
- [ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) -> [ImportExportService.ImportExportService](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L50) -> [DatabaseHelper.DatabaseHelper](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97)
- [ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) -> [ImportExportService.exportAndShareAllFormats](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L88) -> [DatabaseHelper.getLogsBetween](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L179)

### 分层概览

- 下游：
  - exit=`CozeChatResponse.setType` 分层=`UI,Business`
  - exit=`DatabaseHelper.DatabaseHelper` 分层=`UI,Business,Data`

---
## 11. 导出

- Screen: `com.example.smartplanner.UI.ExportFragment`
- UI: [fragment_export.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/fragment_export.xml) / `btnExportData` / `导出数据`

- 触发锚点: [com.example.smartplanner.UI.ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70)
- 签名: `private void shareData() {`

### 下游执行链（静态推断）

- [ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) -> [CozeChatResponse.setType](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L63)
- [ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) -> [ImportExportService.ImportExportService](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L50) -> [DatabaseHelper.DatabaseHelper](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L97)
- [ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70) -> [ImportExportService.exportAndShareAllFormats](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/service/ImportExportService.java#L88) -> [DatabaseHelper.getLogsBetween](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L179)

### 分层概览

- 下游：
  - exit=`CozeChatResponse.setType` 分层=`UI,Business`
  - exit=`DatabaseHelper.DatabaseHelper` 分层=`UI,Business,Data`

---
## 12. 日志分组：查看详情

- Screen: `com.example.smartplanner.UI.LogFragment`
- UI: [item_task_log_group.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/item_task_log_group.xml) / `itemView` / ``

- 触发锚点: [com.example.smartplanner.UI.LogFragment.loadLogs](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41)
- 签名: `private void loadLogs() {`

### 下游执行链（静态推断）

- [LogFragment.loadLogs](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41) -> [LogAdapter.LogAdapter](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L20)
- [LogFragment.loadLogs](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41) -> [TaskLogGroup.getSubTasks](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L28)
- [LogFragment.loadLogs](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41) -> [TaskLogGroup.getTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L12)

### 分层概览

- 下游：
  - exit=`LogAdapter.LogAdapter` 分层=`UI,Business`
  - exit=`TaskLogGroup.getSubTasks` 分层=`UI,Business`

---
## 13. 登录

- Screen: `com.example.smartplanner.user.LoginActivity`
- UI: [activity_login.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/activity_login.xml) / `btn_login` / `开始唤醒`

- 触发锚点: [com.example.smartplanner.user.UserService.login](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31)
- 签名: `public User login(String email, String password) {`

### 上游触发链（静态推断）

- [LoginActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L30) -> [UserService.login](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31)

### 下游执行链（静态推断）

- [UserService.login](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) -> [User.User](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L11)
- [UserService.login](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) -> [User.setEmail](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L24)
- [UserService.login](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) -> [User.setId](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L18)

### 分层概览

- 上游：
  - entry=`LoginActivity.onCreate` ui_event=`LoginActivity.onCreate` 分层=`UI,Business`
- 下游：
  - exit=`User.User` 分层=`Business`
  - exit=`User.setEmail` 分层=`Business`

---
## 14. 注册

- Screen: `com.example.smartplanner.user.RegisterActivity`
- UI: [activity_register.xml](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/res/layout/activity_register.xml) / `btn_register` / `进入`

- 触发锚点: [com.example.smartplanner.user.UserService.register](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19)
- 签名: `public boolean register(User user) {`

### 上游触发链（静态推断）

- [RegisterActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/RegisterActivity.java#L21) -> [UserService.register](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19)

### 下游执行链（静态推断）

- [UserService.register](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19) -> [User.getEmail](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L23)
- [UserService.register](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19) -> [User.getPassword](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L26)
- [UserService.register](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19) -> [User.getUsername](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L20)

### 分层概览

- 上游：
  - entry=`RegisterActivity.onCreate` ui_event=`RegisterActivity.onCreate` 分层=`UI,Business`
- 下游：
  - exit=`User.getEmail` 分层=`Business`
  - exit=`User.getPassword` 分层=`Business`

---
