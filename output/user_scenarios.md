# 用户视角情景地图 (User Scenarios)

- 生成时间: `2026-03-16 15:50:14`
- Target: `D:\nju\源代码解析\TraceSystem\uploads\39ab4337-e30a-409d-8130-6a8dd587bc00`

## 1. 从用户视角：应用怎么启动

- 启动入口: `.user.LoginActivity`（Manifest: [AndroidManifest.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/AndroidManifest.xml)）

## 2. 从用户视角：你能做什么（按页面组织）

### com.example.smartplanner.UI.AiFragment

- 你可能从：应用启动 / 顶部导航 / 历史页面返回 进入本页
- 页面布局: [fragment_ai.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/fragment_ai.xml)
- 你会看到/可以点击的文案（截取）：`AI任务拆分 / 删除 / 开始 / 编辑 / 添加子任务 / 结束本次任务`

#### 典型情景

- 情景：当你想「AI」时
  - 你会点击：`AI任务拆分`（`btnAiTask`）
  - 证据（布局）：[fragment_ai.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/fragment_ai.xml)
  - 触发锚点：[AiApi.getTaskBreakdown#3eafad0801](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/service/AiApi.java#L15)
  - 需求链报告：[com.example.smartplanner.UI.AiFragment_AI_btnAiTask.md](file:///D:/nju/源代码解析/TraceSystem/output/feature_chains/com.example.smartplanner.UI.AiFragment_AI_btnAiTask.md)
- 情景：当你想「任务项：删除」时
  - 你会点击：`删除`（`btnDelete`）
  - 证据（布局）：[task_item.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/task_item.xml)
  - 触发锚点：[AiFragment.onDeleteClick#c1be449bfe](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L253)
  - 触发链（静态推断）：[TaskAdapter.onBindViewHolder#eae509060c](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L68) -> [TaskAdapter$TaskViewHolder.bind#397485bcc8](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onDeleteClick#c1be449bfe](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L253)
  - 执行链（静态推断）：[AiFragment.onDeleteClick#c1be449bfe](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L253) -> [TaskAdapter.setTasks#728bd1badd](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L40)
  - 生成完整需求链：`python main.py --target "D:\nju\源代码解析\TraceSystem\uploads\39ab4337-e30a-409d-8130-6a8dd587bc00" --output "D:\nju\源代码解析\TraceSystem\output" --feature "任务项：删除"`
- 情景：当你想「任务项：勾选完成」时
  - 你会触发：`cbTask`
  - 证据（布局）：[task_item.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/task_item.xml)
  - 触发锚点：[AiFragment.onTaskCheckChanged#3a95e2ddab](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L270)
  - 触发链（静态推断）：[TaskAdapter.onBindViewHolder#eae509060c](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L68) -> [TaskAdapter$TaskViewHolder.bind#397485bcc8](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onTaskCheckChanged#3a95e2ddab](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L270)
  - 执行链（静态推断）：[AiFragment.onTaskCheckChanged#3a95e2ddab](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L270) -> [AiTask.setCompleted#900ddfe857](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L69)
  - 生成完整需求链：`python main.py --target "D:\nju\源代码解析\TraceSystem\uploads\39ab4337-e30a-409d-8130-6a8dd587bc00" --output "D:\nju\源代码解析\TraceSystem\output" --feature "任务项：勾选完成"`
- 情景：当你想「任务项：开始」时
  - 你会点击：`开始`（`btnStartTimer`）
  - 证据（布局）：[task_item.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/task_item.xml)
  - 触发锚点：[AiFragment.onStartTimerClick#cefadc2cc0](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L201)
  - 触发链（静态推断）：[TaskAdapter.onBindViewHolder#eae509060c](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L68) -> [TaskAdapter$TaskViewHolder.bind#397485bcc8](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onStartTimerClick#cefadc2cc0](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L201)
  - 执行链（静态推断）：[AiFragment.onStartTimerClick#cefadc2cc0](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L201) -> [AiTask.getDescription#f3c241661a](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35)
  - 需求链报告：[com.example.smartplanner.UI.AiFragment_TaskAdapter_btnStartTimer.md](file:///D:/nju/源代码解析/TraceSystem/output/feature_chains/com.example.smartplanner.UI.AiFragment_TaskAdapter_btnStartTimer.md)
- 情景：当你想「任务项：编辑」时
  - 你会点击：`编辑`（`btnEdit`）
  - 证据（布局）：[task_item.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/task_item.xml)
  - 触发锚点：[AiFragment.onEditClick#17a896624e](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L212)
  - 触发链（静态推断）：[TaskAdapter.onBindViewHolder#eae509060c](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L68) -> [TaskAdapter$TaskViewHolder.bind#397485bcc8](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96) -> [AiFragment.onEditClick#17a896624e](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L212)
  - 执行链（静态推断）：[AiFragment.onEditClick#17a896624e](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L212) -> [TaskAdapter.getPosition#9c52825423](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L36)
  - 生成完整需求链：`python main.py --target "D:\nju\源代码解析\TraceSystem\uploads\39ab4337-e30a-409d-8130-6a8dd587bc00" --output "D:\nju\源代码解析\TraceSystem\output" --feature "任务项：编辑"`
- 情景：当你想「添加子任务」时
  - 你会点击：`添加子任务`（`btnAddSubTask`）
  - 证据（布局）：[fragment_ai.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/fragment_ai.xml)
  - 触发锚点：[AiApi.getTaskBreakdown#3eafad0801](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/service/AiApi.java#L15)
  - 生成完整需求链：`python main.py --target "D:\nju\源代码解析\TraceSystem\uploads\39ab4337-e30a-409d-8130-6a8dd587bc00" --output "D:\nju\源代码解析\TraceSystem\output" --feature "添加子任务"`
- 情景：当你想「结束本次任务」时
  - 你会点击：`结束本次任务`（`btnEndTaskSession`）
  - 证据（布局）：[fragment_ai.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/fragment_ai.xml)
  - 触发锚点：[AiApi.getTaskBreakdown#3eafad0801](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/service/AiApi.java#L15)
  - 生成完整需求链：`python main.py --target "D:\nju\源代码解析\TraceSystem\uploads\39ab4337-e30a-409d-8130-6a8dd587bc00" --output "D:\nju\源代码解析\TraceSystem\output" --feature "结束本次任务"`

### com.example.smartplanner.UI.LogFragment

- 你可能从：应用启动 / 顶部导航 / 历史页面返回 进入本页
- 页面布局: [item_task_log_group.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/item_task_log_group.xml)

#### 典型情景

- 情景：当你想「日志分组：查看详情」时
  - 你会触发：`itemView`
  - 证据（布局）：[item_task_log_group.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/item_task_log_group.xml)
  - 触发锚点：[LogFragment.loadLogs#a36b8ae1e8](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41)
  - 触发链（静态推断）：[LogFragment.onCreateView#1da0be96d2](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L27) -> [LogFragment.loadLogs#a36b8ae1e8](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41)
  - 执行链（静态推断）：[LogFragment.loadLogs#a36b8ae1e8](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41) -> [TaskLogGroup.getSubTasks#b6ec27981b](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L28)
  - 需求链报告：[com.example.smartplanner.UI.LogFragment_TaskLogGroupAda_8c6826b9.md](file:///D:/nju/源代码解析/TraceSystem/output/feature_chains/com.example.smartplanner.UI.LogFragment_TaskLogGroupAda_8c6826b9.md)

### com.example.smartplanner.user.LoginActivity

- 你可能从：应用启动 / 顶部导航 / 历史页面返回 进入本页
- 页面布局: [activity_login.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/activity_login.xml)
- 你会看到/可以点击的文案（截取）：`开始唤醒`

#### 典型情景

- 情景：当你想「登录」时
  - 你会点击：`开始唤醒`（`btn_login`）
  - 证据（布局）：[activity_login.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/activity_login.xml)
  - 可能提示：`请输入邮箱和密码 / 邮箱或密码错误`
  - 可能涉及本地状态：`SharedPreferences / commit/apply`
  - 可能跳转到：`com.example.smartplanner.UI.MainActivity`
  - 触发锚点：[UserService.login#4bc8b6f908](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) (+1)
  - 触发链（静态推断）：[LoginActivity.onCreate#3d403d2392](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) -> [UserService.login#4bc8b6f908](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31)
  - 执行链（静态推断）：[UserService.login#4bc8b6f908](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) -> [User.setEmail#a374cc5542](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L24)
  - 需求链报告：[com.example.smartplanner.user.LoginActivity_btn_login.md](file:///D:/nju/源代码解析/TraceSystem/output/feature_chains/com.example.smartplanner.user.LoginActivity_btn_login.md)

### com.example.smartplanner.user.RegisterActivity

- 你可能从：应用启动 / 顶部导航 / 历史页面返回 进入本页
- 页面布局: [activity_register.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/activity_register.xml)
- 你会看到/可以点击的文案（截取）：`进入`

#### 典型情景

- 情景：当你想「注册」时
  - 你会点击：`进入`（`btn_register`）
  - 证据（布局）：[activity_register.xml](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/res/layout/activity_register.xml)
  - 可能提示：`注册失败，请重试 / 注册成功，请登录 / 请填写所有字段 / 邮箱已存在`
  - 可能跳转到：`LoginActivity`
  - 触发锚点：[UserService.register#4e5f75331e](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19) (+1)
  - 触发链（静态推断）：[RegisterActivity.onCreate#3d403d2392](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/RegisterActivity.java#L20) -> [UserService.register#4e5f75331e](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19)
  - 执行链（静态推断）：[UserService.register#4e5f75331e](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19) -> [TaskLogDao.insert#85a54e54fd](file:///D:/nju/源代码解析/TraceSystem/uploads/39ab4337-e30a-409d-8130-6a8dd587bc00/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLogDao.java#L13)
  - 需求链报告：[com.example.smartplanner.user.RegisterActivity_btn_register.md](file:///D:/nju/源代码解析/TraceSystem/output/feature_chains/com.example.smartplanner.user.RegisterActivity_btn_register.md)

