# 本地编辑、GitHub 同步与服务器运行指南

本文档适用于以下工作方式：

- 在 Windows 本地使用 VS Code 编辑代码；
- 使用 GitHub 在本地与远程服务器之间同步代码；
- 只在需要运行、训练或使用 GPU 时启动远程服务器；
- 不再依赖 VS Code Remote SSH 进行日常编辑。

## 一、项目位置

GitHub 仓库：

```text
https://github.com/gf-6689/finqa-verifiable-qa
```

Windows 本地项目目录：

```text
E:\Desktop\study_notebook\project\finqa-verifiable-qa
```

远程服务器项目目录：

```text
/root/autodl-tmp/finqa-verifiable-qa/.worktrees/finqa-data-foundation
```

## 二、日常工作流程

推荐顺序是：开始编辑前先拉取，完成编辑后提交并推送，需要运行时再启动服务器并拉取。

### 1. 在本地开始工作前拉取最新代码

打开 Windows PowerShell：

```powershell
Set-Location "E:\Desktop\study_notebook\project\finqa-verifiable-qa"
git pull
git status
```

如果 `git status` 显示工作区干净，即可开始编辑。

### 2. 使用 VS Code 编辑代码

```powershell
Set-Location "E:\Desktop\study_notebook\project\finqa-verifiable-qa"
code .
```

保存文件后，可以随时查看修改：

```powershell
git status
git diff
```

### 3. 在本地提交并推送到 GitHub

确认修改无误后执行：

```powershell
git add .
git commit -m "简要描述本次修改"
git push
```

例如：

```powershell
git add .
git commit -m "feat: improve data preprocessing"
git push
```

`git add .` 会加入当前项目中的全部修改。若只想提交某个文件，可以使用：

```powershell
git add "文件路径"
```

### 4. 在服务器上获取最新代码

需要运行代码时，先启动服务器，再通过 SSH 或服务商终端登录，然后执行：

```bash
cd /root/autodl-tmp/finqa-verifiable-qa/.worktrees/finqa-data-foundation
git pull
git status
```

服务器当前本地分支虽然名为 `codex/finqa-data-foundation`，但它已经跟踪 GitHub 的 `main`，因此可直接执行 `git pull`。

### 5. 在服务器运行代码

进入项目并激活服务器上的运行环境，再执行所需命令。例如：

```bash
cd /root/autodl-tmp/finqa-verifiable-qa/.worktrees/finqa-data-foundation
# 在这里激活项目实际使用的虚拟环境
# 然后运行脚本或测试
python scripts/prepare_data.py
```

实际运行命令应以项目 README 和当前任务为准。虚拟环境、数据集、模型权重、缓存和运行日志通常保留在服务器，不应反复同步到 GitHub。

### 6. 服务器上临时修改了代码怎么办

最好避免本地和服务器同时修改同一文件。如果确实在服务器修改了代码，应先在服务器提交并推送：

```bash
cd /root/autodl-tmp/finqa-verifiable-qa/.worktrees/finqa-data-foundation
git status
git add .
git commit -m "描述服务器上的修改"
git push
```

回到本地后再拉取：

```powershell
Set-Location "E:\Desktop\study_notebook\project\finqa-verifiable-qa"
git pull
```

## 三、服务器关机前检查

在服务器关机前执行：

```bash
cd /root/autodl-tmp/finqa-verifiable-qa/.worktrees/finqa-data-foundation
git status
```

请确认：

- 没有仍在运行的训练、下载或后台任务；
- 需要保留的代码修改已提交并推送到 GitHub；
- 重要的数据集、权重和日志位于持久化磁盘或已有备份；
- 已了解“关机”和“释放/销毁实例”的区别，后者可能删除临时磁盘数据。

代码已推送且没有运行任务时，可以关闭服务器。本地编辑代码不要求服务器保持开机。

## 四、首次克隆到指定本地目录

如果目标目录中还没有 `finqa-verifiable-qa` 文件夹，在 Windows PowerShell 执行：

```powershell
New-Item -ItemType Directory -Force "E:\Desktop\study_notebook\project"
Set-Location "E:\Desktop\study_notebook\project"
git clone https://github.com/gf-6689/finqa-verifiable-qa.git
Set-Location "E:\Desktop\study_notebook\project\finqa-verifiable-qa"
git status
code .
```

## 五、删除旧副本后重新克隆

当前电脑已经有本地副本时，不能直接在同一位置再次克隆。请先确认旧副本没有尚未提交或推送的修改。

### 1. 检查旧副本

```powershell
Set-Location "E:\Desktop\study_notebook\project\finqa-verifiable-qa"
git status
git log -1 --oneline
```

如果存在需要保留的修改，先执行：

```powershell
git add .
git commit -m "保存重新克隆前的本地修改"
git push
```

### 2. 关闭占用该目录的程序

关闭打开该项目的 VS Code 窗口、终端和正在运行的 Python 程序，然后让 PowerShell 离开项目目录：

```powershell
Set-Location "E:\Desktop\study_notebook\project"
```

### 3. 将旧副本改名备份

改名比直接删除更安全：

```powershell
Rename-Item ".\finqa-verifiable-qa" "finqa-verifiable-qa-backup"
```

如果备份目录已经存在，可以使用带日期的名称，例如：

```powershell
Rename-Item ".\finqa-verifiable-qa" "finqa-verifiable-qa-backup-2026-08-13"
```

### 4. 重新克隆

```powershell
git clone https://github.com/gf-6689/finqa-verifiable-qa.git
Set-Location "E:\Desktop\study_notebook\project\finqa-verifiable-qa"
git status
git remote -v
code .
```

确认新副本文件完整、运行正常后，再手动删除备份目录。不要在尚未确认内容时直接删除备份。

## 六、常用检查与问题处理

查看当前状态：

```powershell
git status
```

查看远程地址：

```powershell
git remote -v
```

查看最近提交：

```powershell
git log --oneline -5
```

如果 `git pull` 提示本地存在未提交修改，先运行 `git status`，然后选择提交这些修改，或确认不需要后再另行处理。不要在不清楚影响时使用 `git reset --hard`、强制推送或直接删除 `.git` 目录。

## 七、最简日常命令清单

本地编辑前：

```powershell
Set-Location "E:\Desktop\study_notebook\project\finqa-verifiable-qa"
git pull
code .
```

本地编辑后：

```powershell
git add .
git commit -m "描述本次修改"
git push
```

服务器运行前：

```bash
cd /root/autodl-tmp/finqa-verifiable-qa/.worktrees/finqa-data-foundation
git pull
```

