# api-auto-demo 接口自动化测试项目

基于 **pytest + requests + PyYAML + Allure** 的接口自动化测试框架 Demo。

被测对象是本地运行的服务 `http://127.0.0.1:8000`（JWT 鉴权，登录接口 `/api/login/`），当前覆盖登录、用户信息、角色管理（增删改查）三类接口。`BASE_URL` 在 [common/request_util.py](common/request_util.py) 中配置，支持通过环境变量 `API_BASE_URL` 覆盖（默认 `http://127.0.0.1:8000`，例如 `API_BASE_URL=http://192.168.1.100:8000 pytest`），跑用例前请先启动被测后端服务。

---

## 1. 项目结构

```
api-auto-demo/
├── pytest.ini                    # pytest 配置（pythonpath、日志、默认参数）
├── requirements.txt              # 依赖清单（pip freeze 完整快照）
├── .gitignore                    # Git 忽略规则（venv、日志、报告等本地产物）
├── first_req.py                  # 入门示例脚本：手动发请求、体验封装方法
├── .claude/                      # Claude Code 项目级配置
│   └── skills/                   # 项目级 skills：git-save（合并推送）、comments-check（注释检查）
├── docker/                       # 容器化构建
│   └── Dockerfile                # Jenkins 自定义镜像（Python3/venv/git + 北京时区）
├── common/                       # 公共层
│   ├── __init__.py
│   ├── logger.py                 # 日志：控制台 + 滚动文件（logs/test.log，5MB×3 个）
│   └── request_util.py           # 统一请求封装 send_request() + Allure 请求/响应附件
├── data/                         # 测试数据（YAML，与代码分离）
│   ├── login/
│   │   └── login.yaml            # 登录用例（含正向、反向）
│   ├── role_manage/
│   │   ├── add_role.yaml         # 新增角色用例
│   │   ├── delete_role.yaml      # 删除角色用例
│   │   ├── search_role.yaml      # 查询角色用例
│   │   └── update_role.yaml      # 修改角色用例
│   └── user_info/
│       └── user_info.yaml        # 用户信息用例（含鉴权反向用例）
├── testcases/                    # 测试代码
│   ├── conftest.py               # 全局 fixture：token、鉴权头、前置造数
│   ├── login/test_login.py
│   ├── role_manage/
│   │   ├── test_add_role.py
│   │   ├── test_delete_role.py
│   │   ├── test_search_role.py
│   │   └── test_update_role.py
│   └── user_info/test_user_info.py
├── logs/                         # 运行日志（自动生成）
├── allure-results/               # Allure 原始结果（运行后生成）
├── allure-report/                # Allure HTML 报告（generate 后生成）
└── venv/                         # Python 虚拟环境
```

约定：`data/` 下按业务模块建目录，一个接口一个 YAML 文件；`testcases/` 下目录结构与 `data/` 一一对应，一个 YAML 对应一个测试文件。

---

## 2. 安装依赖

```bash
# 1. 创建并激活虚拟环境（Windows）
cd api-auto-demo
python -m venv venv
venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt
```

核心依赖：

| 包 | 用途 |
|---|---|
| pytest | 测试框架，parametrize 数据驱动 |
| requests | 发送 HTTP 请求 |
| PyYAML | 解析 YAML 用例数据 |
| allure-pytest | 生成 Allure 报告原始数据 |

> 说明：`requirements.txt` 是 `pip freeze` 导出的完整快照（含传递依赖），核心包如上表。

**Allure 命令行工具**（`allure generate` / `allure open` 需要，与 Python 包是两回事，需单独安装）：

- Windows（Scoop）：`scoop install allure`
- 或到 [Allure 官方 Release](https://github.com/allure-framework/allure2/releases) 下载压缩包解压后，把 `bin` 目录加入 PATH。

---

## 3. 运行命令

所有命令都必须在 **api-auto-demo 项目根目录**下执行（`pytest.ini` 里 `pythonpath = .` 保证能 import `common`，且 YAML 数据是用相对路径 `data/...` 打开的）。

### 3.1 全量运行

```bash
pytest
```

`pytest.ini` 已配置 `addopts = -v -s`（默认详细输出 + 不捕获 print）和 `log_cli = true`（实时打印日志），无需额外参数。

### 3.2 运行单个文件

```bash
pytest testcases/login/test_login.py
```

### 3.3 运行单条用例

用例的 parametrize id 就是 YAML 里的 `case_id`：

```bash
# 按 case_id 精确指定
pytest testcases/login/test_login.py::test_login[login_001]

# 按关键字过滤（匹配用例名 / case_id）
pytest -k "login_002"
pytest -k "鉴权"            # 只跑鉴权反向用例
```

### 3.4 生成 Allure 报告

```bash
# 1. 跑用例并收集结果（--clean-alluredir 先清空旧结果，避免历史数据混入）
pytest --alluredir=allure-results --clean-alluredir

# 2. 生成 HTML 报告
allure generate allure-results -o allure-report --clean

# 3. 本地打开报告（自动启动浏览器）
allure open allure-report
```

报告里每个用例都能看到 [request_util.py](common/request_util.py) 自动附加的完整 Request / Response 内容（`allure.attach`）。

---

## 4. 数据驱动方式（YAML + parametrize）

测试数据和测试代码完全分离：用例数据全部写在 `data/` 的 YAML 里，测试文件只负责"加载数据 → 发请求 → 断言"。

### 4.1 YAML 用例格式

一个文件是一个用例列表（list），每个元素是一条用例：

```yaml
- case_id: login_001                 # 用例编号（同时作为 parametrize 的 id）
  case_name: 登录成功_正确账号密码   # 用例名称
  case_type: positive                # positive 正向 / negative 反向
  method: POST                       # HTTP 方法
  url: /api/login/                   # 接口路径（拼在 BASE_URL 后面）
  headers:                           # 请求头
    Content-Type: application/json
  body:                              # 请求体（GET 类接口用 params）
    username: superadmin
    password: a66abb5684c45962d887564f08346e8d
    captcha: ""
  need_auth: true                    # 可选，是否需要带 JWT 鉴权头（默认 true）
  expected:                          # 期望值，断言用
    status_code: 200                 # HTTP 状态码
    code: 2000                       # 业务码
    msg: Request successful          # 业务提示，字符串直接全等比较
```

关键字段说明：

| 字段 | 必填 | 说明 |
|---|---|---|
| `case_id` | 是 | 用例编号，同时用作 parametrize 的显示 id |
| `case_name` | 是 | 用例名称 |
| `case_type` | 否 | `positive` / `negative`，标记正反向 |
| `method` / `url` | 是 | 请求方法和路径 |
| `headers` / `body` / `params` | 否 | 请求头、JSON 请求体、URL 查询参数 |
| `need_auth` | 否 | 是否附加 JWT 鉴权头，**默认 `true`**（见第 5 节） |
| `expected` | 是 | 期望值：`status_code`、业务 `code`、`msg` |

`expected.msg` 支持两种形态，断言代码按类型分别处理：

- **字符串**：直接全等比较，如 `msg: Request successful`；
- **字典**：逐 key 比对，用于结构化错误信息，如：

  ```yaml
  expected:
    status_code: 200
    code: 401
    msg:
      code: token_not_valid
  ```

### 4.2 parametrize 加载

测试文件顶部用 `yaml.safe_load` 一次性加载 YAML，再交给 `@pytest.mark.parametrize`：

```python
with open("data/login/login.yaml", encoding="utf-8") as f:
    login_cases = yaml.safe_load(f)

@pytest.mark.parametrize("case", login_cases, ids=[c["case_id"] for c in login_cases])
def test_login(case):
    resp = send_request(
        method=case["method"],
        url=case["url"],
        headers=case.get("headers"),
        json_data=case.get("body"),
    )
    assert resp.status_code == case["expected"]["status_code"]
    result = resp.json()
    assert result["code"] == case["expected"]["code"]
    assert result["msg"] == case["expected"]["msg"]
```

效果：YAML 里有几条用例，`test_login` 就自动跑几遍，Allure 里每条用例用 `case_id` 展示（`login_001`、`login_002`……）。

### 4.3 动态参数怎么处理

角色 id、角色名、时间戳这类运行时才知道的值，YAML 里用 `{xxx}` 占位标注，由 **fixture 在代码里注入/覆盖**。例如查询角色：

```python
# search_role.yaml 里 params 写了 name: "{role_name}" 作占位
# 代码里用 fixture 返回的真实角色名覆盖它：
params = {**case.get("params", {}), "name": create_role["name"]}
```

同理，删除角色把 `role_to_delete["id"]` 合进 body，修改角色把 `create_role` 的整套字段合进 body。这样 YAML 保持"数据描述"的纯粹性，动态值一律在测试代码侧解决。

---

## 5. 鉴权处理（JWT fixture + 正反向）

鉴权逻辑集中在 [testcases/conftest.py](testcases/conftest.py)，通过两个 session 级 fixture 实现。

### 5.1 两个 fixture

```python
@pytest.fixture(scope="session")
def access_token():
    """调 /api/login/ 登录，取出 JWT token（整轮测试只登录一次）"""
    resp = send_request("POST", "/api/login/",
                        json_data={"username": "superadmin",
                                   "password": "a66abb5684c45962d887564f08346e8d",
                                   "captcha": ""})
    return resp.json()["data"]["access"]

@pytest.fixture(scope="session")
def auth_headers(access_token):
    """拼成标准鉴权头，供所有业务用例引用"""
    return {"Authorization": f"JWT {access_token}"}
```

`scope="session"` 意味着 **整轮测试只登录一次**，所有用例复用同一个 token，避免每个用例都调登录接口拖慢执行。

### 5.2 正向用例：默认带鉴权头

业务用例把 `auth_headers` 写进函数参数即可，请求头合并时鉴权头优先：

```python
def test_user_info(case, auth_headers):
    headers = case.get("headers", {})
    if case.get("need_auth", True):   # 默认 True，YAML 不写也带鉴权
        headers = {**case.get("headers", {}), **auth_headers}
    resp = send_request(...)
```

### 5.3 反向用例：`need_auth` 开关

`case.get("need_auth", True)` 用 `.get()` 取默认值——YAML 里没写这个键就是正向带鉴权；写了 `need_auth: false` 则跳过合并，不带 token 发请求。结合 YAML 里自定义的 headers，覆盖三类反向场景（见 `data/user_info/user_info.yaml`）：

| case_id | 场景 | YAML 写法 | 期望结果 |
|---|---|---|---|
| user_info_002 | 不带 token | `need_auth: false`，headers 无 Authorization | `code: 4000`，"身份认证信息未提供。" |
| user_info_003 | 非法 token | `need_auth: false` + `Authorization: "JWT invalid_token_123"` | `code: 401`，msg 为 `{code: token_not_valid}` 字典 |
| user_info_004 | 前缀错误（Bearer） | `need_auth: false` + `Authorization: "Bearer ..."` | `code: 4000`，"身份认证信息未提供。" |

> 注意：`need_auth: false` 时要小心 YAML 的布尔写法——`false` 而不是字符串 `"false"`。

---

## 6. 前置造数与清理策略

角色管理的增删改查是链路：查/改需要先有一条角色，删需要有一条可删的角色。前置造数和清理都放在 [testcases/conftest.py](testcases/conftest.py) 的 fixture 里。

### 6.1 create_role：造数 + 用后清理（查、改共用）

```python
@pytest.fixture(scope="session")
def create_role(auth_headers):
    ts = str(int(time.time() * 1000))
    body = {"name": f"auto_role_{ts}", "key": f"auto_role_key_{ts}", ...}
    resp = send_request("POST", "/api/system/role/", ...)
    result = resp.json()
    assert result["code"] == 2000, f"前置创建角色失败: {result}"   # fail fast
    ...从返回里取出 id/name/key 等全部字段...
    yield {...角色完整字段...}
    # teardown：用例结束后删除，避免数据堆积
    send_request("DELETE", f"/api/system/role/{role_id}/", headers=auth_headers)
```

要点：

- **唯一性防重**：`name`/`key` 用毫秒时间戳 `auto_role_{ts}` 拼成，避免重名冲突；
- **fixture 内断言（fail fast）**：造数接口失败时立刻报错并明确指出"是前置造数挂了"，而不是让后面查/改用例报一堆"角色不存在"的莫名错误；
- **yield 前造数、yield 后清理**：`search`、`update` 用例通过函数参数引用它，自动获得数据；全部用完后自动 DELETE 清理。

### 6.2 role_to_delete：只造数、不清理（删除用例专用）

和 `create_role` 造数逻辑相同，但 **没有 teardown 清理**——因为删除接口本身就是被测对象，这条数据由用例执行 DELETE 时"消费掉"。

### 6.3 用例内 try/finally 清理（新增用例）

`test_add_role` 是新增接口自己造数据，不依赖 fixture，清理放在用例内部：

```python
resp = send_request("POST", "/api/system/role/", ...)
role_id = resp.json()["data"]["id"]
try:
    ...断言...
finally:
    # 无论断言成败，都删掉刚创建的角色，防止脏数据残留
    send_request("DELETE", f"/api/system/role/{role_id}/", headers=auth_headers)
```

### 6.4 清理策略小结

| 场景 | 造数方式 | 清理方式 |
|---|---|---|
| 查询 / 修改角色 | `create_role` fixture（session 级，查改共用一条） | fixture teardown 自动 DELETE |
| 删除角色 | `role_to_delete` fixture | 不清理，用例删除接口本身消费掉 |
| 新增角色 | 用例内自己 POST | 用例内 try/finally DELETE |

统一原则：**谁造数谁清理**，保证每轮跑完环境里不残留 `auto_role_*` 脏数据，用例可重复执行。

---

## 7. Jenkins 构建（Docker）

Jenkins 使用自定义镜像构建，包含 Python3/venv/git/时区配置，Dockerfile 见 [docker/Dockerfile](docker/Dockerfile)。

构建命令：

```bash
docker build -t my-jenkins:lts .
```

新镜像启动命令：

```bash
docker run -d --name jenkins -p 8081:8080 -p 50000:50000 -v jenkins_home:/var/jenkins_home --dns 223.5.5.5 --dns 114.114.114.114 --add-host host.docker.internal:host-gateway --restart unless-stopped my-jenkins:lts
```

---

## 附：日志

运行日志由 [common/logger.py](common/logger.py) 统一管理：

- 控制台实时输出（配合 `pytest.ini` 的 `log_cli = true`）；
- 同时写入 `logs/test.log`，滚动文件（单文件 5MB，保留 3 个历史），避免日志无限膨胀；
- `send_request` 会记录每次请求的 URL、参数、状态码、耗时和响应片段（超过 500 字符截断）。

---

## 变更记录

| 日期 | 变更内容 |
|---|---|
| 2026-12-25 | 新增项目级 skills（git-save、comments-check）；BASE_URL 支持 API_BASE_URL 环境变量覆盖 |
| 2026-12-26 | 新增 Jenkins 自定义镜像（docker/Dockerfile）及构建启动说明 |
