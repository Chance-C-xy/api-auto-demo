---
name: git-save
description: 一键保存推送流程：前置检查 → 询问要合并到 master 的分支 → 按项目现状更新 README（含变更记录追加）→ 生成提交信息初稿给用户确认（不加 Co-Authored-By 行）→ 推送安全检查并推送到远程仓库（GitHub/Gitee）→ 输出摘要。当用户说 git-save、提交并推送、推送并提交、保存代码、合并推送、推送代码时使用。
argument-hint: [可选：要合并到 master 的分支名；不填则列出本地分支询问用户]
user-invocable: true
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion
---

# git-save · 合并并推送保存

把当前项目代码合并到 master、更新 README、推送到远程仓库（GitHub/Gitee）的一键流程。执行真实的 git 操作（本机 GitHub 已配置走 443 端口，git 命令直接可用）。

## 执行流程

### 第 1 步：前置检查

1. 定位仓库根目录：`git rev-parse --show-toplevel`，之后所有 git 命令都在根目录执行。
2. `git status` 检查工作区：有未提交的改动 → 列出文件，询问用户怎么处理（先提交 / 一并纳入本次提交 / 放弃）。
3. `git fetch origin` 后对比本地与远程（`git status -sb`、`git log origin/master..master`），向用户报告领先/落后情况。

### 第 2 步：合并分支（每次询问用户）

1. `git branch` 列出本地分支，询问用户指定要合并到 master 的分支（$ARGUMENTS 给了分支名就直接用；用户说"不合并"也可跳过本步）。
2. 当前已在 master 且没有其他分支 → 自动跳过本步。
3. `git checkout master` → `git pull --rebase origin master` 同步远程。
4. `git merge <用户指定的分支>` 合并。
5. 冲突处理：立即停下，用 `git diff --name-only --diff-filter=U` 列出冲突文件，让用户手动解决；绝不自动 force、绝不自动丢弃任何一方的改动。用户解决并 `git add` 后再继续。

### 第 3 步：更新 README（通用规则，任何项目都适用）

1. 找 README 文件（README.md / README.txt / readme.md，都没有就新建 README.md）。
2. 对照项目实际情况核对已有章节，过期就改、缺了就补：
   - 项目结构：目录树与实际文件不一致就重新生成；
   - 安装依赖：requirements.txt / package.json / pyproject.toml 变了就同步；
   - 运行命令：启动、测试、构建命令变了就更新；
   - 核心机制说明：如数据驱动、鉴权、造数清理等章节，按代码现状逐条核对，必要时新增说明。
3. 在 README 末尾「变更记录」表格追加一行：`日期 | 变更内容`。（不做 commit 号回填：commit hash 由提交内容决定，amend 会改变 hash，无法在提交内自引用。）
4. 原则：README 必须与当前代码一致，不虚构、不保留过期内容。

### 第 4 步：提交信息初稿（用户确认后才提交）

1. 根据 `git diff --stat` 和 README 变更自动生成中文提交信息初稿：一行标题 + 要点列表。
2. 展示给用户确认，用户可修改；确认后才执行 commit。
3. 铁律：提交信息不加 Co-Authored-By 行（用户明确要求）。

### 第 5 步：推送安全与执行

1. 扫描待提交文件：`.env`、`id_rsa`、`*.pem`、含明文密码/token 的配置 → 发现立即停下并警告，不得提交。
2. 确认 `.gitignore` 覆盖了 venv/、__pycache__/、logs/、allure-results/、.pytest_cache/ 等本地产物目录，未覆盖的先补上。
3. `git commit`。
4. 按用户要求推送：GitHub 用 `git push origin master`；Gitee 用 `git push gitee master`（本仓库已统一使用 master 分支，Gitee 远程名 `gitee`）。用户没指定时询问推送哪些远程。
5. push 被拒（远程有新提交）：`git pull --rebase origin master` 后重试；仍不行、必须 force 时：先记录旧 commit 号 → 明确告知用户并获得确认 → 用 `git push --force-with-lease origin master`。
6. 推送后用 `git ls-remote --symref origin HEAD` 验证远程已更新到新 commit。

### 第 6 步：输出摘要

- 合并了哪个分支、改了哪些文件、README 更新了什么、最终 commit 号、远程验证结果。

## 铁律

- 提交信息不加 Co-Authored-By 行。
- 合并冲突立即停下交给用户，绝不自动 force、绝不丢弃任何改动。
- force push 必须先记录旧 commit 号并得到用户确认。
- 敏感文件（.env、密钥、私钥）一律不提交，发现即停下。
- README 内容与实际代码保持一致，不虚构。
- 每一步关键操作前让用户知情（列出将执行的命令）。
