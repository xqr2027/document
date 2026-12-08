import subprocess
import sys
import json
import os
from datetime import datetime

LOG_FILE = "upload_log.json"

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_log(log_data):
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, ensure_ascii=False, indent=4)

def run_git(args, desc, show_output=False):
    """统一执行 git 命令，带 utf-8 兜底，失败即退出"""
    res = subprocess.run(args, capture_output=True, text=True,
                         encoding='utf-8', errors='ignore')
    if res.returncode != 0:
        print(f"❌ {desc} 失败：\n{res.stderr.strip()}")
        sys.exit(1)
    if show_output and res.stdout.strip():
        print(res.stdout.strip())
    return res

def main():
    # 🌟 第一步：先同步远程。--autostash 兜底任何"已跟踪但未提交"的脏改动
    print("正在同步远程仓库 (pull --rebase --autostash)...")
    run_git(["git", "pull", "--rebase", "--autostash", "origin", "main"],
            "拉取远程代码")

    name = input("file name: ").strip()
    if not name:
        print("❌ 文件名不能为空！")
        sys.exit(1)

    if input(f"是否将 {name} 更新至仓库？(Y/N): ").upper() != 'Y':
        print("取消成功")
        sys.exit(0)

    status = run_git(["git", "status", "--porcelain"], "检查工作区")
    if not status.stdout.strip():
        print(f"\n⚠️ 工作区是干净的，没有检测到新文件或修改！")
        print(f"请先将 '{name}' 相关文件放入文件夹，再运行此脚本。\n")
        sys.exit(0)

    # 此时日志已是 pull 之后的最新版，编号绝不会和另一台电脑撞
    log_data = load_log()
    next_id = max((item['id'] for item in log_data), default=0) + 1
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    commit_msg = f"增加 {name} [#{next_id:03d}] [{timestamp}]"
    print(f"\n📝 准备提交: {commit_msg}")

    # 🌟 关键修复：在 add 之前就把日志写好，让它和模板文件同批提交
    log_data.append({
        "id": next_id,
        "timestamp": timestamp,
        "name": name,
        "commit_msg": commit_msg
    })
    save_log(log_data)

    print("正在执行 git add...")
    run_git(["git", "add", "."], "git add")

    print("正在提交...")
    run_git(["git", "commit", "-m", commit_msg], "git commit", show_output=True)

    print("正在推送到 GitHub (push)...")
    run_git(["git", "push"], "git push")

    print(f"\n✅ 成功！'{name}' 已更新至仓库。")
    print(f"📊 当前进度：第 {next_id} 次上传 | 时间：{timestamp}\n")

if __name__ == "__main__":
    main()