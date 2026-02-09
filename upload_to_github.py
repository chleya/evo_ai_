#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量上传项目到 GitHub
"""
import os
import subprocess
import json
from datetime import datetime

PROJECTS_DIR = r'F:\skill'
GITHUB_USER = 'chleya'

def run_git_command(cmd, cwd=None):
    """运行 git 命令"""
    try:
        result = subprocess.run(
            cmd, shell=True, cwd=cwd,
            capture_output=True, text=True,
            encoding='utf-8', errors='replace'
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, '', str(e)

def process_project(project_name):
    """处理单个项目"""
    project_path = os.path.join(PROJECTS_DIR, project_name)
    repo_url = f'https://github.com/{GITHUB_USER}/{project_name}.git'
    
    print(f"\n{'='*60}")
    print(f"处理项目: {project_name}")
    print(f"路径: {project_path}")
    
    # 检查是否是 git 仓库
    git_dir = os.path.join(project_path, '.git')
    is_git_repo = os.path.exists(git_dir)
    
    status = "待处理"
    result_url = "-"
    
    try:
        if not is_git_repo:
            # 初始化新仓库
            print("-> 初始化新仓库...")
            success, out, err = run_git_command('git init', cwd=project_path)
            if not success:
                print(f"  [X] git init 失败: {err}")
                status = "初始化失败"
                return project_name, status, result_url
            
            # 创建 .gitignore (如果不存在)
            gitignore_path = os.path.join(project_path, '.gitignore')
            if not os.path.exists(gitignore_path):
                with open(gitignore_path, 'w', encoding='utf-8') as f:
                    f.write("""__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so
*.egg
*.egg-info/
dist/
build/
.venv/
venv/
env/
.DS_Store
*.log
""")
                print("  -> 创建 .gitignore")
            
            # 添加 remote
            print(f"-> 添加 remote origin...")
            run_git_command(f'git remote add origin {repo_url}', cwd=project_path)
        
        # 检查是否有 remote origin
        success, out, err = run_git_command('git remote -v', cwd=project_path)
        has_remote = 'origin' in out
        
        if has_remote:
            print(f"  Remote origin 已存在: {out.strip()}")
        else:
            print(f"-> 添加 remote origin...")
            run_git_command(f'git remote add origin {repo_url}', cwd=project_path)
        
        # 添加所有文件
        print("-> 添加文件...")
        success, out, err = run_git_command('git add -A', cwd=project_path)
        if not success:
            print(f"  [X] git add 失败: {err}")
            status = "添加文件失败"
            return project_name, status, result_url
        
        # 检查是否有提交
        success, out, err = run_git_command('git log --oneline -1', cwd=project_path)
        has_commit = success and out.strip()
        
        if not has_commit:
            # 创建初始提交
            commit_msg = f"Initial commit: {project_name} (2026-02-06)"
            print(f"-> 创建提交: {commit_msg}")
            # 配置用户信息（如果未设置）
            run_git_command('git config user.email "chleya@github.com"', cwd=project_path)
            run_git_command('git config user.name "chleya"', cwd=project_path)
            success, out, err = run_git_command(f'git commit -m "{commit_msg}"', cwd=project_path)
            if not success:
                print(f"  [X] git commit 失败: {err}")
                status = "提交失败"
                return project_name, status, result_url
        else:
            print(f"  已有提交: {out.strip()}")
        
        # 获取当前分支名称
        success, out, err = run_git_command('git rev-parse --abbrev-ref HEAD', cwd=project_path)
        branch = out.strip() if success else 'master'
        print(f"  当前分支: {branch}")
        
        # 推送到 GitHub
        print(f"-> 推送到 GitHub (分支: {branch})...")
        # 先尝试普通推送，如果失败则使用 force push
        success, out, err = run_git_command(f'git push -u origin {branch}', cwd=project_path)
        if not success:
            if 'Updates were rejected' in err or 'non-fast-forward' in err:
                print(f"  -> 使用 force push (分支: {branch})...")
                success, out, err = run_git_command(f'git push -u origin {branch} --force', cwd=project_path)
        
        if success:
            print(f"  [OK] 推送成功!")
            status = "已上传"
            result_url = f"github.com/{GITHUB_USER}/{project_name}"
        else:
            print(f"  [X] 推送失败: {err}")
            status = "推送失败"
    
    except Exception as e:
        print(f"  [X] 错误: {e}")
        status = "处理出错"
    
    return project_name, status, result_url

def main():
    """主函数"""
    print("=== 开始批量上传项目到 GitHub ===")
    print(f"GitHub 用户名: {GITHUB_USER}")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 获取所有项目目录
    projects = []
    for item in os.listdir(PROJECTS_DIR):
        item_path = os.path.join(PROJECTS_DIR, item)
        if os.path.isdir(item_path) and item not in ['.git', '__pycache__']:
            projects.append(item)
    
    projects.sort()
    print(f"\n找到 {len(projects)} 个项目\n")
    
    # 处理每个项目
    results = []
    for project in projects:
        name, status, url = process_project(project)
        results.append((name, status, url))
    
    # 生成报告
    print(f"\n{'='*60}")
    print("== 生成报告...")
    
    report = f"""# GitHub 上传状态

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**GitHub 用户名**: {GITHUB_USER}

## 统计

- **总计**: {len(results)} 个项目
- **成功**: {sum(1 for _, status, _ in results if '已上传' in status)} 个
- **失败**: {sum(1 for _, status, _ in results if '失败' in status or '出错' in status)} 个
- **待处理**: {sum(1 for _, status, _ in results if '待处理' in status)} 个

## 详细列表

| 项目 | 状态 | 仓库URL |
|------|------|---------|
"""
    
    for name, status, url in sorted(results):
        emoji = "OK" if '已上传' in status else "X" if '失败' in status or '出错' in status else "等待"
        report += f"| {name} | {emoji} {status} | {url} |\n"
    
    # 保存报告
    report_path = os.path.join(PROJECTS_DIR, 'GITHUB_UPLOAD_STATUS.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n[OK] 报告已保存到: {report_path}")
    print(f"\n{'='*60}")
    print("== 完成!")
    
    return results

if __name__ == '__main__':
    main()
