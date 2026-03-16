# 追踪与定位报告 (Trace Report)

- 生成时间: `2026-01-31 21:13:20`

## 2. Execution Traces (V2)

### Execution Trace: [com.example.smartplanner.TaskLogGroupAdapter$OnGroupClickListener.onClick#1470607d9b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TaskLogGroupAdapter.java#L21)

**Downstream Calls (Forward Trace)**

No downstream calls found.

### Execution Trace: [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28)

**Downstream Calls (Forward Trace)**

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.updateDisplay#5685dfa103`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.updateDisplay#5685dfa103](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:154](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | `private void updateDisplay(long millis) {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.pauseTimer#6a61d5179e`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.pauseTimer#6a61d5179e](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L134) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:134](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L134) | `private void pauseTimer() {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.resetTimer#26184969dd -> TimerActivity.updateDisplay#5685dfa103`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.resetTimer#26184969dd](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L140) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:140](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L140) | `private void resetTimer() {` |
| 3 | [com.example.smartplanner.TimerActivity.updateDisplay#5685dfa103](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:154](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | `private void updateDisplay(long millis) {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.startTimer#b064917bd5 -> TaskLog.setTaskId#c004bb6f9d`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.startTimer#b064917bd5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | `private void startTimer() {` |
| 3 | [com.example.smartplanner.model.TaskLog.setTaskId#c004bb6f9d](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L39) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskLog.java:39](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L39) | `public void setTaskId(int taskId) {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.startTimer#b064917bd5 -> TaskLog.setActionType#4d809e1873`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.startTimer#b064917bd5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | `private void startTimer() {` |
| 3 | [com.example.smartplanner.model.TaskLog.setActionType#4d809e1873](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L47) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskLog.java:47](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L47) | `public void setActionType(String actionType) {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.startTimer#b064917bd5 -> TaskLog.setActionTime#853e852633`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.startTimer#b064917bd5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | `private void startTimer() {` |
| 3 | [com.example.smartplanner.model.TaskLog.setActionTime#853e852633](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L55) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskLog.java:55](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L55) | `public void setActionTime(long actionTime) {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.startTimer#b064917bd5 -> TaskLog.setChecked#6a22a62f3b`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.startTimer#b064917bd5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | `private void startTimer() {` |
| 3 | [com.example.smartplanner.model.TaskLog.setChecked#6a22a62f3b](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L79) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskLog.java:79](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L79) | `public void setChecked(boolean checked) {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.startTimer#b064917bd5 -> TimerActivity.getPickerMillis#de5191d8e6`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.startTimer#b064917bd5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | `private void startTimer() {` |
| 3 | [com.example.smartplanner.TimerActivity.getPickerMillis#de5191d8e6](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L148) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:148](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L148) | `private long getPickerMillis() {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.startTimer#b064917bd5 -> TaskLog.setDuration#48b3c41685`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.startTimer#b064917bd5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | `private void startTimer() {` |
| 3 | [com.example.smartplanner.model.TaskLog.setDuration#48b3c41685](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\TaskLog.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/TaskLog.java#L71) | `public void setDuration(int duration) {` |

`TimerActivity.onCreate#3d403d2392 -> TimerActivity.startTimer#b064917bd5 -> TimerActivity.updateDisplay#5685dfa103`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.TimerActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:28](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L28) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.TimerActivity.startTimer#b064917bd5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:71](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L71) | `private void startTimer() {` |
| 3 | [com.example.smartplanner.TimerActivity.updateDisplay#5685dfa103](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\TimerActivity.java:154](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/TimerActivity.java#L154) | `private void updateDisplay(long millis) {` |


### Execution Trace: [com.example.smartplanner.database.DatabaseHelper.onCreate#a826574875](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/database/DatabaseHelper.java#L101)

**Downstream Calls (Forward Trace)**

No downstream calls found.

### Execution Trace: [com.example.smartplanner.UI.MainActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/UI/MainActivity.java#L17)

**Downstream Calls (Forward Trace)**

No downstream calls found.

### Execution Trace: [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29)

**Downstream Calls (Forward Trace)**

`LoginActivity.onCreate#3d403d2392 -> AiTask.toString#a135813e62`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.model.AiTask.toString#a135813e62](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L73) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\model\AiTask.java:73](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/model/AiTask.java#L73) | `@Override public String toString() {` |

`LoginActivity.onCreate#3d403d2392 -> User.getId#4281cd98df`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.user.User.getId#4281cd98df](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L17) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:17](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L17) | `public int getId() { return id; }` |

`LoginActivity.onCreate#3d403d2392 -> UserService.login#4bc8b6f908 -> User.setId#57aecdebb5`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.user.UserService.login#4bc8b6f908](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | `public User login(String email, String password) {` |
| 3 | [com.example.smartplanner.user.User.setId#57aecdebb5](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L18) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:18](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L18) | `public void setId(int id) { this.id = id; }` |

`LoginActivity.onCreate#3d403d2392 -> UserService.login#4bc8b6f908 -> User.setPassword#777dada6a0`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.user.UserService.login#4bc8b6f908](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | `public User login(String email, String password) {` |
| 3 | [com.example.smartplanner.user.User.setPassword#777dada6a0](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L27) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:27](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L27) | `public void setPassword(String password) { this.password = password; }` |

`LoginActivity.onCreate#3d403d2392 -> UserService.login#4bc8b6f908 -> User.setUsername#712985f890`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.user.UserService.login#4bc8b6f908](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | `public User login(String email, String password) {` |
| 3 | [com.example.smartplanner.user.User.setUsername#712985f890](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L21) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:21](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L21) | `public void setUsername(String username) { this.username = username; }` |

`LoginActivity.onCreate#3d403d2392 -> UserService.login#4bc8b6f908 -> User.setEmail#a374cc5542`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.user.UserService.login#4bc8b6f908](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:31](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L31) | `public User login(String email, String password) {` |
| 3 | [com.example.smartplanner.user.User.setEmail#a374cc5542](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L24) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\User.java:24](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/User.java#L24) | `public void setEmail(String email) { this.email = email; }` |

`LoginActivity.onCreate#3d403d2392 -> LoginActivity.setupEmailAutocomplete#d3dec44fc6 -> UserService.getAllEmails#a053fe0c12`

| Step | Method | Location | Signature |
|------|--------|----------|-----------|
| 1 | [com.example.smartplanner.user.LoginActivity.onCreate#3d403d2392](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:29](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L29) | `@Override protected void onCreate(Bundle savedInstanceState) {` |
| 2 | [com.example.smartplanner.user.LoginActivity.setupEmailAutocomplete#d3dec44fc6](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L79) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\LoginActivity.java:79](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/LoginActivity.java#L79) | `private void setupEmailAutocomplete() {` |
| 3 | [com.example.smartplanner.user.UserService.getAllEmails#a053fe0c12](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L67) | [d:\nju\源代码解析\SourceCode\test\smartplanner\app\src\main\java\com\example\smartplanner\user\UserService.java:67](file:///d:/nju/源代码解析/SourceCode/test/smartplanner/app/src/main/java/com/example/smartplanner/user/UserService.java#L67) | `public List<String> getAllEmails() {` |


