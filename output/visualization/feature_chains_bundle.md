# 用户需求链可视化汇总 (Bundled Feature Chain Visualization)

- 生成时间: `2026-01-28 20:55:38`
- Target: `d:\nju\源代码解析\SourceCode\test\smartplanner`

## 目录

- 1. [开始](#id_1eafe65c26)
- 2. [重置](#id_0557a7a9b4)
- 3. [AI](#id_5e08bc5c54)
- 4. [任务项：删除](#id_05fd8383c2)
- 5. [任务项：勾选完成](#id_c75742edc5)
- 6. [任务项：开始](#id_07cf2b3241)
- 7. [任务项：编辑](#id_189ea8c440)
- 8. [添加子任务](#id_a779909dc5)
- 9. [结束本次任务](#id_5447cf99af)
- 10. [分享数据](#id_8b2036c4b9)
- 11. [导出](#id_684890a520)
- 12. [日志分组：查看详情](#id_a16b80af1a)
- 13. [登录](#id_21045c3b5b)
- 14. [注册](#id_a26964d42c)

## 开始
<a id="id_1eafe65c26"></a>

```mermaid
flowchart TD
  N0["TimerActivity.onCreate"]
  N1["TimerActivity.pauseTimer"]
  N0 --> N1
```

**节点位置**
- 1. [com.example.smartplanner.TimerActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L29)
- 2. [com.example.smartplanner.TimerActivity.pauseTimer](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L134)

---
## 重置
<a id="id_0557a7a9b4"></a>

```mermaid
flowchart TD
  N0["TimerActivity.onCreate"]
  N1["TimerActivity.resetTimer"]
  N2["TimerActivity.updateDisplay"]
  N0 --> N1
  N1 --> N2
```

**节点位置**
- 1. [com.example.smartplanner.TimerActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L29)
- 2. [com.example.smartplanner.TimerActivity.resetTimer](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L140)
- 3. [com.example.smartplanner.TimerActivity.updateDisplay](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154)

---
## AI
<a id="id_5e08bc5c54"></a>

```mermaid
flowchart TD
  N0["AiFragment.showAiTaskDialog"]
  N1["TaskLogGroup.setTitle"]
  N0 --> N1
```

**节点位置**
- 1. [com.example.smartplanner.UI.AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78)
- 2. [com.example.smartplanner.TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)

---
## 任务项：删除
<a id="id_05fd8383c2"></a>

```mermaid
flowchart TD
  N0["TaskAdapter.onBindViewHolder"]
  N1["TaskAdapter.bind"]
  N2["AiFragment.onDeleteClick"]
  N3["TaskLogGroup.setTitle"]
  N0 --> N1
  N1 --> N2
  N2 --> N3
```

**节点位置**
- 1. [com.example.smartplanner.TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69)
- 2. [com.example.smartplanner.TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96)
- 3. [com.example.smartplanner.UI.AiFragment.onDeleteClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L254)
- 4. [com.example.smartplanner.TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)

---
## 任务项：勾选完成
<a id="id_c75742edc5"></a>

```mermaid
flowchart TD
  N0["TaskAdapter.onBindViewHolder"]
  N1["TaskAdapter.bind"]
  N2["AiFragment.onTaskCheckChanged"]
  N3["AiTask.setCompleted"]
  N0 --> N1
  N1 --> N2
  N2 --> N3
```

**节点位置**
- 1. [com.example.smartplanner.TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69)
- 2. [com.example.smartplanner.TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96)
- 3. [com.example.smartplanner.UI.AiFragment.onTaskCheckChanged](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L271)
- 4. [com.example.smartplanner.model.AiTask.setCompleted](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L69)

---
## 任务项：开始
<a id="id_07cf2b3241"></a>

```mermaid
flowchart TD
  N0["TaskAdapter.onBindViewHolder"]
  N1["TaskAdapter.bind"]
  N2["AiFragment.onStartTimerClick"]
  N3["AiTask.getDescription"]
  N0 --> N1
  N1 --> N2
  N2 --> N3
```

**节点位置**
- 1. [com.example.smartplanner.TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69)
- 2. [com.example.smartplanner.TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96)
- 3. [com.example.smartplanner.UI.AiFragment.onStartTimerClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L202)
- 4. [com.example.smartplanner.model.AiTask.getDescription](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L35)

---
## 任务项：编辑
<a id="id_189ea8c440"></a>

```mermaid
flowchart TD
  N0["TaskAdapter.onBindViewHolder"]
  N1["TaskAdapter.bind"]
  N2["AiFragment.onEditClick"]
  N3["TaskAdapter.getPosition"]
  N0 --> N1
  N1 --> N2
  N2 --> N3
```

**节点位置**
- 1. [com.example.smartplanner.TaskAdapter.onBindViewHolder](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L69)
- 2. [com.example.smartplanner.TaskAdapter.bind](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L96)
- 3. [com.example.smartplanner.UI.AiFragment.onEditClick](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L213)
- 4. [com.example.smartplanner.TaskAdapter.getPosition](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskAdapter.java#L36)

---
## 添加子任务
<a id="id_a779909dc5"></a>

```mermaid
flowchart TD
  N0["AiFragment.showAiTaskDialog"]
  N1["TaskLogGroup.setTitle"]
  N0 --> N1
```

**节点位置**
- 1. [com.example.smartplanner.UI.AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78)
- 2. [com.example.smartplanner.TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)

---
## 结束本次任务
<a id="id_5447cf99af"></a>

```mermaid
flowchart TD
  N0["AiFragment.showAiTaskDialog"]
  N1["TaskLogGroup.setTitle"]
  N0 --> N1
```

**节点位置**
- 1. [com.example.smartplanner.UI.AiFragment.showAiTaskDialog](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/AiFragment.java#L78)
- 2. [com.example.smartplanner.TaskLogGroup.setTitle](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroup.java#L16)

---
## 分享数据
<a id="id_8b2036c4b9"></a>

```mermaid
flowchart TD
  N0["ExportFragment.shareData"]
  N1["CozeChatResponse.setType"]
  N0 --> N1
```

**节点位置**
- 1. [com.example.smartplanner.UI.ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70)
- 2. [com.example.smartplanner.model.CozeChatResponse.setType](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L63)

---
## 导出
<a id="id_684890a520"></a>

```mermaid
flowchart TD
  N0["ExportFragment.shareData"]
  N1["CozeChatResponse.setType"]
  N0 --> N1
```

**节点位置**
- 1. [com.example.smartplanner.UI.ExportFragment.shareData](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/ExportFragment.java#L70)
- 2. [com.example.smartplanner.model.CozeChatResponse.setType](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/CozeChatResponse.java#L63)

---
## 日志分组：查看详情
<a id="id_a16b80af1a"></a>

```mermaid
flowchart TD
  N0["LogFragment.loadLogs"]
  N1["LogAdapter.LogAdapter"]
  N0 --> N1
```

**节点位置**
- 1. [com.example.smartplanner.UI.LogFragment.loadLogs](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/LogFragment.java#L41)
- 2. [com.example.smartplanner.LogAdapter.LogAdapter](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/LogAdapter.java#L20)

---
## 登录
<a id="id_21045c3b5b"></a>

```mermaid
flowchart TD
  N0["LoginActivity.onCreate"]
  N1["UserService.login"]
  N2["User.User"]
  N0 --> N1
  N1 --> N2
```

**节点位置**
- 1. [com.example.smartplanner.user.LoginActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L30)
- 2. [com.example.smartplanner.user.UserService.login](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31)
- 3. [com.example.smartplanner.user.User.User](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L11)

---
## 注册
<a id="id_a26964d42c"></a>

```mermaid
flowchart TD
  N0["RegisterActivity.onCreate"]
  N1["UserService.register"]
  N2["User.getEmail"]
  N0 --> N1
  N1 --> N2
```

**节点位置**
- 1. [com.example.smartplanner.user.RegisterActivity.onCreate](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/RegisterActivity.java#L21)
- 2. [com.example.smartplanner.user.UserService.register](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L19)
- 3. [com.example.smartplanner.user.User.getEmail](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L23)

---
