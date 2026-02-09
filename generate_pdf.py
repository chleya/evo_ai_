#!/usr/bin/env python3
"""
PTEAC Paper PDF Generator

This script generates a PDF version of the PTEAC research paper
from Markdown source using LaTeX or direct conversion tools.

Requirements:
    - pandoc (for Markdown to LaTeX/PDF conversion)
    - miktex or texlive (for LaTeX to PDF)
    - OR: pip install markdown-weasyprint (alternative)

Usage:
    python generate_pdf.py [--format pdf|latex] [--output OUTPUT]

Author: PTEAC Research Team
Date: 2026-02-05
"""

import os
import subprocess
import argparse
import sys
from pathlib import Path

# Configuration
PAPER_SOURCE = "pteac_paper_draft.md"
OUTPUT_DIR = "."

# IEEE期刊格式的基础LaTeX模板
LATEX_TEMPLATE = r"""\documentclass[10pt,twocolumn]{article}
\usepackage{times}
\usepackage{cite}
\usepackage{amsmath}
\usepackage{graphicx}
\usepackage{hyperref}
\usepackage{booktabs}
\usepackage{caption}

% Page geometry
\usepackage{geometry}
\geometry{
    left=0.625in,
    right=0.625in,
    top=0.75in,
    bottom=0.75in
}

% Author info (for final version - remove for blind review)
%\author{
%    Author Name\\
%    Institution\\
%    Email
%}

\title{PTEAC: Bio-Evo-Cognitive AGI System with Phase Transition-Enabled Adaptive Cognition}

\begin{document}

\maketitle
\begin{abstract}
This paper presents PTEAC (Phase Transition-Enabled Adaptive Cognition), a novel Bio-Evo-Cognitive Artificial General Intelligence system that integrates evolutionary dynamics, energy-based survival mechanisms, and cognitive adaptation through structural plasticity. Our system demonstrates three fundamental properties: (1) energy network effects where larger populations exhibit superior energy completion rates, (2) strong negative correlation between rejection rate and survival rate (r = -0.94), and (3) superlinear agent population growth (7.5x increase from initial conditions). Through 24-hour monitoring experiments across Small (4→16 agents) and Medium (16→127 agents) configurations, we demonstrate robust self-organization and emergent cognitive capabilities without explicit programming of high-level behaviors.

\textbf{Keywords:} Artificial General Intelligence, Evolutionary Computation, Energy-Based Models, Phase Transitions, Multi-Agent Systems, Self-Organization
\end{abstract}

\input{content}

\end{document}
"""

def check_pandoc():
    """检查pandoc是否已安装"""
    try:
        subprocess.run(['pandoc', '--version'], 
                      capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def check_latex():
    """检查LaTeX是否已安装"""
    try:
        subprocess.run(['pdflatex', '--version'], 
                      capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def convert_markdown_to_latex(source_file, output_file):
    """使用pandoc将Markdown转换为LaTeX"""
    cmd = [
        'pandoc',
        source_file,
        '-o', output_file,
        '--from', 'markdown',
        '--to', 'latex',
        '--standalone',
        '--metadata', 'title=PTEAC: Bio-Evo-Cognitive AGI System',
        '--bibliography', 'references.bib',
        '--csl', 'ieee.csl'
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print(f"✓ Converted {source_file} to {output_file}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Pandoc conversion failed: {e}")
        return False

def generate_pdf_with_pandoc(source_file, output_file):
    """使用pandoc直接生成PDF"""
    cmd = [
        'pandoc',
        source_file,
        '-o', output_file,
        '--from', 'markdown',
        '--to', 'pdf',
        '--standalone',
        '--metadata', 'title=PTEAC: Bio-Evo-Cognitive AGI System',
        '--pdf-engine', 'pdflatex'
    ]
    
    try:
        subprocess.run(cmd, check=True, timeout=120)
        print(f"✓ Generated PDF: {output_file}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ PDF generation failed: {e}")
        return False
    except subprocess.TimeoutExpired:
        print("✗ PDF generation timed out")
        return False

def generate_pdf_manual(latex_file, output_file):
    """使用pdflatex手动生成PDF"""
    # 复制模板到工作目录
    template_file = os.path.join(OUTPUT_DIR, "pteac_template.tex")
    with open(template_file, 'w', encoding='utf-8') as f:
        f.write(LATEX_TEMPLATE)
    
    # 读取LaTeX内容
    with open(latex_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 移除m开头和m结尾的部分（pandoc生成的元数据）
    content = content.replace('\\m\\etadata', '').replace('\\m\\endmetadata', '')
    
    # 合并模板和内容
    full_latex = LATEX_TEMPLATE.replace('\\input{content}', content)
    
    with open(template_file, 'w', encoding='utf-8') as f:
        f.write(full_latex)
    
    # 运行pdflatex
    cmd = ['pdflatex', '-interaction=nonstopmode', '-output-directory', OUTPUT_DIR, template_file]
    
    try:
        subprocess.run(cmd, check=True, timeout=120)
        
        # 重命名输出文件
        base_name = os.path.splitext(template_file)[0]
        generated_pdf = base_name + '.pdf'
        if os.path.exists(generated_pdf):
            os.rename(generated_pdf, output_file)
            print(f"✓ Generated PDF: {output_file}")
            return True
        
        print(f"✗ PDF file not found after compilation")
        return False
    
    except subprocess.CalledProcessError as e:
        print(f"✗ LaTeX compilation failed: {e}")
        return False
    except subprocess.TimeoutExpired:
        print("✗ LaTeX compilation timed out")
        return False

def create_html_version(source_file, output_file):
    """生成HTML版本（用于预览）"""
    cmd = [
        'pandoc',
        source_file,
        '-o', output_file,
        '--from', 'markdown',
        '--to', 'html',
        '--standalone',
        '--metadata', 'title=PTEAC: Bio-Evo-Cognitive AGI System',
        '--css', 'style.css'
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print(f"✓ Generated HTML: {output_file}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ HTML generation failed: {e}")
        return False

def install_requirements():
    """安装必要的依赖"""
    print("Checking/Installing requirements...")
    
    # 检查并提示安装pandoc
    if not check_pandoc():
        print("⚠ Pandoc not found. Please install:")
        print("   Windows: https://pandoc.org/installing.html")
        print("   macOS: brew install pandoc")
        print("   Linux: apt install pandoc")
        return False
    
    # 检查并提示安装LaTeX
    if not check_latex():
        print("⚠ LaTeX not found. Please install:")
        print("   Windows: https://miktex.org/")
        print("   macOS: https://www.tug.org/mactex/")
        print("   Linux: apt install texlive-latex-base")
        return False
    
    return True

def main():
    parser = argparse.ArgumentParser(description='Generate PTEAC paper PDF')
    parser.add_argument('--format', choices=['pdf', 'latex', 'html', 'all'], 
                       default='pdf', help='Output format')
    parser.add_argument('--output', '-o', default=None, 
                       help='Output file name')
    parser.add_argument('--source', '-s', default=PAPER_SOURCE,
                       help='Source Markdown file')
    
    args = parser.parse_args()
    
    # 检查源文件
    if not os.path.exists(args.source):
        print(f"✗ Source file not found: {args.source}")
        print("Please ensure pteac_paper_draft.md exists in the current directory.")
        return 1
    
    # 设置输出文件名
    if args.output:
        output_base = os.path.splitext(args.output)[0]
    else:
        output_base = os.path.splitext(args.source)[0]
    
    success = False
    
    if args.format in ['pdf', 'all']:
        # 尝试使用pandoc直接生成PDF
        if check_pandoc() and check_latex():
            pdf_file = f"{output_base}.pdf" if args.format == 'all' else args.output or f"{output_base}.pdf"
            success = generate_pdf_with_pandoc(args.source, pdf_file) or success
        else:
            # 降级为两步：Markdown -> LaTeX -> PDF
            print("Direct PDF not available, using two-step conversion...")
            latex_file = f"{output_base}.tex"
            if convert_markdown_to_latex(args.source, latex_file):
                pdf_file = f"{output_base}.pdf" if args.format == 'all' else args.output or f"{output_base}.pdf"
                success = generate_pdf_manual(latex_file, pdf_file) or success
    
    if args.format in ['latex', 'all']:
        latex_file = args.output or f"{output_base}.tex"
        success = convert_markdown_to_latex(args.source, latex_file) or success
    
    if args.format in ['html', 'all']:
        html_file = args.output or f"{output_base}.html"
        success = create_html_version(args.source, html_file) or success
    
    if success:
        print("\n✓ PDF generation complete!")
        print(f"  Output: {output_base}.pdf")
    else:
        print("\n✗ PDF generation failed.")
        print("\nTo generate PDF, please install:")
        print("1. Pandoc: https://pandoc.org/installing.html")
        print("2. MiKTeX (Windows) or TeX Live (Linux/macOS)")
        print("\nThen run:")
        print(f"  pandoc {args.source} -o paper.pdf --pdf-engine=pdflatex")
        
        # 生成简单的HTML预览作为备选
        print("\n✓ Generating HTML preview instead...")
        create_html_version(args.source, f"{output_base}.html")
        print(f"  Preview available: {output_base}.html")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
