import subprocess
import sys
import json
import os
import argparse
from datetime import datetime

LOG_FILE = "upload_log.json"
CHANGELOG_FILE = "CHANGELOG.md" # 🌟 新增：给人看的日志文件

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_log(log_data):
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, ensure_ascii=False, indent=4)

# 🌟 新增：生成 Markdown 格式的更新日志
def generate_changelog(log_data):
    md_content = "# 📜 仓库更新日志 (Changelog)\n\n"
    md_content += "> 本文件由 `upload.py` 自动生成，记录每次代码上传的历史。\n\n"
    md_content += "| 编号 | 更新时间 | 模块/文件 | 提交信息 |\n"
    md_content += "| :---: | :---: | :--- | :--- |\n"
    
    # 倒序遍历，让最新的记录显示在最上面
    for log in reversed(log_data):
        # 对提交信息进行转义，防止表格格式错乱
        msg = log['commit_msg'].replace('|', '\\|')
        md_content += f"| **#{log['id']:03d}** | {log['timestamp']} | {log['name']} | {msg} |\n"
        
    with open(CHANGELOG_FILE, 'w', encoding='utf-8') as f:
        f.write(md_content)

def run_git(args, desc, show_output=False):
    res = subprocess.run(args, capture_output=True, text=True,
                         encoding='utf-8', errors='ignore')
    if res.returncode != 0:
        print(f"❌ {desc} 失败：\n{res.stderr.strip()}")
        sys.exit(1)
    if show_output and res.stdout.strip():
        print(res.stdout.strip())
    return res

def main():
    parser = argparse.ArgumentParser(description="自动提交并推送 Git 仓库")
    parser.add_argument("--name", "-n", type=str, help="指定要上传的文件/模块名称")
    parser.add_argument("--yes", "-y", action="store_true", help="跳过 Y/N 确认提示，直接提交")
    parser.add_argument("--find", "-f", action="store_true", help="查看当前有哪些更改还未推送到 GitHub")
    parser.add_argument("--message", "-m", type=str, help="自定义 commit 信息")
    args = parser.parse_args()

    if args.find:
        print("🔍 正在检查未推送的更改...\n")
        log_res = subprocess.run(["git", "log", "origin/main..HEAD", "--oneline", "--stat"], 
                                 capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if log_res.stdout.strip():
            print("📦 【已提交但未推送的 Commit】:")
            print(log_res.stdout)
        else:
            print("✅ 没有已提交但未推送的 Commit。")
        print("-" * 50)
        status_res = subprocess.run(["git", "status", "--short"], 
                                    capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if status_res.stdout.strip():
            print("📝 【工作区未提交的修改】:")
            print(status_res.stdout)
        else:
            print("✅ 工作区干净，没有未提交的修改。")
        sys.exit(0)

    if args.name:
        name = args.name.strip()
    else:
        name = input("file name: ").strip()

    if not name:
        print("❌ 文件名不能为空！")
        sys.exit(1)

    if not args.yes:
        if input(f"是否将 {name} 更新至仓库？(Y/N): ").upper() != 'Y':
            print("取消成功")
            sys.exit(0)

    print("正在同步远程仓库 (pull --rebase --autostash)...")
    run_git(["git", "pull", "--rebase", "--autostash", "origin", "main"], "拉取远程代码")

    status = run_git(["git", "status", "--porcelain"], "检查工作区")
    if not status.stdout.strip():
        print(f"\n⚠️ 工作区是干净的，没有检测到新文件或修改！")
        print(f"请先将 '{name}' 相关文件放入文件夹，再运行此脚本。\n")
        sys.exit(0)

    log_data = load_log()
    next_id = max((item['id'] for item in log_data), default=0) + 1
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if args.message:
        commit_msg = args.message
    else:
        commit_msg = f"增加 {name} [#{next_id:03d}] [{timestamp}]"
        
    print(f"\n📝 准备提交: {commit_msg}")

    log_data.append({
        "id": next_id, "timestamp": timestamp, "name": name, "commit_msg": commit_msg
    })
    
    # 🌟 保存 JSON 并生成 Markdown 日志
    save_log(log_data)
    generate_changelog(log_data) 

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
