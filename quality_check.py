#!/usr/bin/env python3
"""
Quality Check Script for Evo Ecosystem

This script validates code quality across all Python files in the Evo ecosystem
with comprehensive checks for:
- Syntax validation
- Error handling coverage
- Type hints completeness
- Edge case handling
- Documentation completeness

Usage:
    python quality_check.py [--path PATH] [--threshold THRESHOLD] [--json]

Author: Evo Quality Assurance
Date: 2026-02-05
"""

import ast
import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any


@dataclass
class QualityIssue:
    """Represents a single quality issue"""
    file: str
    line: int
    column: int
    category: str
    severity: str  # ERROR, WARNING, INFO
    message: str
    rule_id: str


@dataclass
class FileQualityResult:
    """Quality assessment result for a single file"""
    file: str
    syntax_valid: bool
    syntax_errors: List[str] = field(default_factory=list)
    issues_count: int = 0
    quality_score: float = 1.0
    critical_issues: int = 0
    warnings_count: int = 0
    info_count: int = 0
    issues: List[QualityIssue] = field(default_factory=list)


class QualityChecker:
    """Main quality checking engine"""
    
    # Quality scoring weights
    WEIGHTS = {
        'syntax': 0.30,
        'error_handling': 0.25,
        'type_hints': 0.20,
        'edge_cases': 0.15,
        'documentation': 0.10
    }
    
    def __init__(self, path: str = '.', threshold: float = 0.80):
        self.path = Path(path)
        self.threshold = threshold
        self.issues: List[QualityIssue] = []
        self.results: Dict[str, FileQualityResult] = {}
    
    def run(self) -> Dict:
        """Execute full quality check"""
        print(f"[CHECK] Starting quality check at: {self.path}")
        print("=" * 60)
        
        # Find all Python files
        python_files = self._find_python_files()
        print(f"[FILE] Found {len(python_files)} Python files\n")
        
        # Check each file
        for file_path in python_files:
            relative_path = str(file_path.relative_to(self.path.parent))
            result = self._check_file(file_path, relative_path)
            self.results[relative_path] = result
            
            # Print summary
            status = "[OK]" if result.syntax_valid else "[FAIL]"
            score_bar = self._score_bar(result.quality_score)
            print(f"[FILE] {relative_path}: {score_bar} {result.quality_score:.0%} "
                  f"(issues: {result.issues_count})")
        
        print("\n" + "=" * 60)
        
        # Generate final report
        report = self._generate_report()
        
        # Print summary
        self._print_summary(report)
        
        return report
    
    def _find_python_files(self) -> List[Path]:
        """Find all Python files in the path"""
        if self.path.is_file() and self.path.suffix == '.py':
            return [self.path]
        
        # Exclude common non-quality-checked directories
        exclude_patterns = {'__pycache__', '.git', 'node_modules', 'venv', '.venv'}
        
        python_files = []
        for root, dirs, files in os.walk(self.path):
            # Remove excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_patterns]
            
            for file in files:
                if file.endswith('.py'):
                    python_files.append(Path(root) / file)
        
        return python_files
    
    def _check_file(self, file_path: Path, relative_path: str) -> FileQualityResult:
        """Perform all quality checks on a single file"""
        result = FileQualityResult(file=str(relative_path), syntax_valid=False)
        
        # Read file content
        try:
            content = file_path.read_text(encoding='utf-8')
        except Exception as e:
            result.issues.append(QualityIssue(
                file=relative_path, line=1, column=0,
                category='io', severity='ERROR',
                message=f'Cannot read file: {e}', rule_id='IO-001'
            ))
            return result
        
        # 1. Syntax validation
        syntax_ok, syntax_errors = self._check_syntax(content, relative_path)
        result.syntax_valid = syntax_ok
        result.syntax_errors = syntax_errors
        
        if not syntax_ok:
            for error in syntax_errors:
                result.issues.append(QualityIssue(
                    file=relative_path, line=error.get('line', 1), 
                    column=error.get('column', 0),
                    category='syntax', severity='ERROR',
                    message=error.get('message', 'Syntax error'), rule_id='SYNTAX-001'
                ))
            return result  # Can't continue if syntax is invalid
        
        # 2. Parse AST for deeper analysis
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            result.syntax_valid = False
            result.issues.append(QualityIssue(
                file=relative_path, line=e.lineno or 1, column=e.offset or 0,
                category='syntax', severity='ERROR',
                message=f'Syntax error: {e.msg}', rule_id='SYNTAX-002'
            ))
            return result
        
        # 3. Error handling check
        error_handling_score, error_issues = self._check_error_handling(tree, content, relative_path)
        result.issues.extend(error_issues)
        
        # 4. Type hints check
        type_hints_score, type_issues = self._check_type_hints(tree, content, relative_path)
        result.issues.extend(type_issues)
        
        # 5. Edge case handling check
        edge_cases_score, edge_case_issues = self._check_edge_cases(tree, content, relative_path)
        result.issues.extend(edge_case_issues)
        
        # 6. Documentation check
        docs_score, doc_issues = self._check_documentation(tree, content, relative_path)
        result.issues.extend(doc_issues)
        
        # Calculate overall quality score
        result.quality_score = self._calculate_overall_score(
            1.0 if result.syntax_valid else 0.0,
            error_handling_score,
            type_hints_score,
            edge_cases_score,
            docs_score
        )
        
        result.issues_count = len(result.issues)
        result.critical_issues = len([i for i in result.issues if i.severity == 'ERROR'])
        result.warnings_count = len([i for i in result.issues if i.severity == 'WARNING'])
        result.info_count = len([i for i in result.issues if i.severity == 'INFO'])
        
        return result
    
    def _check_syntax(self, content: str, file_path: str) -> Tuple[bool, List[Dict]]:
        """Validate Python syntax"""
        errors = []
        try:
            ast.parse(content)
            return True, []
        except SyntaxError as e:
            errors.append({
                'line': e.lineno,
                'column': e.offset,
                'message': e.msg
            })
            return False, errors
        except Exception as e:
            errors.append({'line': 1, 'column': 0, 'message': str(e)})
            return False, errors
    
    def _check_error_handling(self, tree: ast.AST, content: str, 
                               file_path: str) -> Tuple[float, List[QualityIssue]]:
        """Check error handling coverage"""
        issues = []
        total_tries = 0
        total_handled = 0
        
        class ErrorHandlerAnalyzer(ast.NodeVisitor):
            def __init__(self):
                self.try_count = 0
                self.except_count = 0
                self.issues = []
            
            def visit_Try(self, node):
                self.try_count += 1
                if len(node.handlers) == 0:
                    self.issues.append(QualityIssue(
                        file=file_path, line=node.lineno, column=0,
                        category='error_handling', severity='WARNING',
                        message='Try block without except handler', rule_id='ERR-001'
                    ))
                else:
                    self.except_count += len(node.handlers)
                    for handler in node.handlers:
                        if handler.type is None:
                            self.issues.append(QualityIssue(
                                file=file_path, line=handler.lineno, column=0,
                                category='error_handling', severity='WARNING',
                                message='Bare except clause (catch-all)', rule_id='ERR-002'
                            ))
                        else:
                            self.except_count += 1
                
                self.generic_visit(node)
        
        analyzer = ErrorHandlerAnalyzer()
        analyzer.visit(tree)
        
        issues.extend(analyzer.issues)
        
        # Calculate score
        if analyzer.try_count == 0:
            score = 0.5  # No try-except found
        elif analyzer.except_count < analyzer.try_count:
            score = 0.6  # Some try blocks lack handlers
        else:
            score = 1.0
        
        return score, issues
    
    def _check_type_hints(self, tree: ast.AST, content: str, 
                          file_path: str) -> Tuple[float, List[QualityIssue]]:
        """Check type hints completeness"""
        issues = []
        functions_with_args = 0
        functions_with_return = 0
        total_args = 0
        typed_args = 0
        
        class TypeHintAnalyzer(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                nonlocal functions_with_args, functions_with_return, total_args, typed_args
                
                # Check function arguments
                args = node.args
                if args.args:
                    functions_with_args += 1
                    for arg in args.args:
                        total_args += 1
                        if arg.annotation:
                            typed_args += 1
                
                # Check return type
                if node.returns:
                    functions_with_return += 1
                else:
                    # Function without return type hint
                    issues.append(QualityIssue(
                        file=file_path, line=node.lineno, column=0,
                        category='type_hints', severity='INFO',
                        message=f'Function "{node.name}" missing return type hint', 
                        rule_id='TYPE-001'
                    ))
                
                self.generic_visit(node)
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
        
        analyzer = TypeHintAnalyzer()
        analyzer.visit(tree)
        
        # Check for missing argument type hints
        if total_args > 0 and typed_args < total_args:
            missing = total_args - typed_args
            issues.append(QualityIssue(
                file=file_path, line=1, column=0,
                category='type_hints', severity='INFO',
                message=f'{missing}/{total_args} arguments lack type hints', 
                rule_id='TYPE-002'
            ))
        
        # Calculate score
        if functions_with_args == 0:
            score = 1.0  # No functions found
        else:
            arg_score = typed_args / total_args if total_args > 0 else 1.0
            return_score = functions_with_return / functions_with_args
            score = (arg_score * 0.6 + return_score * 0.4)
        
        return score, issues
    
    def _check_edge_cases(self, tree: ast.AST, content: str, 
                          file_path: str) -> Tuple[float, List[QualityIssue]]:
        """Check edge case handling"""
        issues = []
        
        class EdgeCaseAnalyzer(ast.NodeVisitor):
            def visit_If(self, node):
                # Check for None checks
                source = ast.get_source_segment(content, node)
                if source and ('== None' in source or 'is None' in source):
                    pass  # Good - explicit None check
                elif source and '!= None' in source or 'is not None' in source:
                    pass  # Good
                
                self.generic_visit(node)
            
            def visit_Assert(self, node):
                # Assertions indicate edge case consideration
                pass
                
            def visit_Try(self, node):
                # Check for specific exception types
                for handler in node.handlers:
                    if handler.type is None:
                        pass  # Already caught in error handling
                    elif isinstance(handler.type, ast.Name) and handler.type.id == 'Exception':
                        issues.append(QualityIssue(
                            file=file_path, line=handler.lineno, column=0,
                            category='edge_cases', severity='INFO',
                            message='Consider catching more specific exceptions', 
                            rule_id='EDGE-001'
                        ))
                self.generic_visit(node)
        
        analyzer = EdgeCaseAnalyzer()
        analyzer.visit(tree)
        
        # Check for empty list/string handling
        patterns = [
            (r'for\s+\w+\s+in\s+', 'Loop without explicit empty collection check'),
        ]
        
        for pattern, message in patterns:
            if re.search(pattern, content):
                issues.append(QualityIssue(
                    file=file_path, line=1, column=0,
                    category='edge_cases', severity='INFO',
                    message=f'Potential edge case: {message}', rule_id='EDGE-002'
                ))
        
        # Score based on issues found vs complexity
        complexity = len(list(tree.body))
        issue_density = len(issues) / max(complexity, 1)
        
        if issue_density < 0.1:
            score = 1.0
        elif issue_density < 0.3:
            score = 0.8
        else:
            score = 0.6
        
        return score, issues
    
    def _check_documentation(self, tree: ast.AST, content: str, 
                             file_path: str) -> Tuple[float, List[QualityIssue]]:
        """Check documentation completeness"""
        issues = []
        has_module_docstring = ast.get_docstring(tree)
        
        if not has_module_docstring:
            issues.append(QualityIssue(
                file=file_path, line=1, column=0,
                category='documentation', severity='WARNING',
                message='Missing module docstring', rule_id='DOC-001'
            ))
        
        # Check function docstrings
        functions_with_docs = 0
        total_functions = 0
        
        class DocstringAnalyzer(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                nonlocal functions_with_docs, total_functions
                total_functions += 1
                if ast.get_docstring(node):
                    functions_with_docs += 1
                else:
                    issues.append(QualityIssue(
                        file=file_path, line=node.lineno, column=0,
                        category='documentation', severity='INFO',
                        message=f'Function "{node.name}" missing docstring', 
                        rule_id='DOC-002'
                    ))
                self.generic_visit(node)
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
        
        analyzer = DocstringAnalyzer()
        analyzer.visit(tree)
        
        # Check for TODO/FIXME comments
        todo_pattern = re.compile(r'(TODO|FIXME|HACK|XXX)', re.IGNORECASE)
        todos = todo_pattern.findall(content)
        if todos:
            issues.append(QualityIssue(
                file=file_path, line=1, column=0,
                category='documentation', severity='INFO',
                message=f'Found {len(todos)} TODO/FIXME comment(s)', rule_id='DOC-003'
            ))
        
        # Calculate score
        if total_functions == 0:
            score = 1.0 if has_module_docstring else 0.5
        else:
            doc_ratio = functions_with_docs / total_functions
            module_score = 1.0 if has_module_docstring else 0.5
            score = (doc_ratio * 0.7 + module_score * 0.3)
        
        return score, issues
    
    def _calculate_overall_score(self, syntax: float, error_handling: float,
                                  type_hints: float, edge_cases: float,
                                  documentation: float) -> float:
        """Calculate weighted overall quality score"""
        return (
            syntax * self.WEIGHTS['syntax'] +
            error_handling * self.WEIGHTS['error_handling'] +
            type_hints * self.WEIGHTS['type_hints'] +
            edge_cases * self.WEIGHTS['edge_cases'] +
            documentation * self.WEIGHTS['documentation']
        )
    
    def _score_bar(self, score: float) -> str:
        """Get score bar for display"""
        if score >= 0.9:
            return '[PASS]'
        elif score >= 0.8:
            return '[WARN]'
        elif score >= 0.6:
            return '[CHECK]'
        else:
            return '[FAIL]'
    
    def _generate_report(self) -> Dict:
        """Generate comprehensive quality report"""
        total_files = len(self.results)
        valid_files = sum(1 for r in self.results.values() if r.syntax_valid)
        all_scores = [r.quality_score for r in self.results.values()]
        avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
        
        # Count issues by category
        category_counts = {}
        severity_counts = {'ERROR': 0, 'WARNING': 0, 'INFO': 0}
        
        for result in self.results.values():
            for issue in result.issues:
                category_counts[issue.category] = category_counts.get(issue.category, 0) + 1
                severity_counts[issue.severity] = severity_counts.get(issue.severity, 0) + 1
        
        # Build file results
        file_results = {}
        for path, result in self.results.items():
            file_results[path] = {
                'syntax_valid': result.syntax_valid,
                'syntax_errors': result.syntax_errors,
                'issues_count': result.issues_count,
                'quality_score': round(result.quality_score, 3),
                'critical_issues': result.critical_issues
            }
        
        report = {
            'project': 'Evo Ecosystem Quality Check',
            'timestamp': datetime.now().isoformat(),
            'path': str(self.path),
            'summary': {
                'total_files': total_files,
                'syntax_valid_count': valid_files,
                'average_score': round(avg_score, 3),
                'passing': avg_score >= self.threshold
            },
            'files': file_results,
            'issue_breakdown': {
                'by_category': category_counts,
                'by_severity': severity_counts
            },
            'quality_threshold': self.threshold
        }
        
        return report
    
    def _print_summary(self, report: Dict):
        """Print summary to console"""
        summary = report['summary']
        issue_breakdown = report['issue_breakdown']
        
        print(f"[REPORT] QUALITY SUMMARY")
        print("-" * 40)
        print(f"  Files checked:     {summary['total_files']}")
        print(f"  Syntax valid:      {summary['syntax_valid_count']}/{summary['total_files']}")
        print(f"  Average score:     {summary['average_score']:.1%}")
        print(f"  Threshold:         {self.threshold:.0%}")
        print()
        print(f"  Issues by severity:")
        for severity, count in issue_breakdown['by_severity'].items():
            icon = {'ERROR': '[X]', 'WARNING': '[!]', 'INFO': '[i]'}.get(severity, '[?]')
            print(f"    {icon} {severity}:     {count}")
        print()
        
        if summary['passing']:
            print(f"[PASS] QUALITY CHECK PASSED ({summary['average_score']:.1%} >= {self.threshold:.0%})")
        else:
            print(f"[FAIL] QUALITY CHECK FAILED ({summary['average_score']:.1%} < {self.threshold:.0%})")
            print("\n[WARNING] Issues need to be addressed before merging.")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Quality check for Evo ecosystem code'
    )
    parser.add_argument(
        '--path', '-p', default='.',
        help='Path to check (default: current directory)'
    )
    parser.add_argument(
        '--threshold', '-t', type=float, default=0.80,
        help='Minimum quality score threshold (default: 0.80)'
    )
    parser.add_argument(
        '--json', '-j', action='store_true',
        help='Output results as JSON'
    )
    parser.add_argument(
        '--output', '-o', default=None,
        help='Output file for JSON results'
    )
    
    args = parser.parse_args()
    
    # Run quality check
    checker = QualityChecker(path=args.path, threshold=args.threshold)
    report = checker.run()
    
    # Output JSON if requested
    if args.json or args.output:
        output_path = args.output or 'quality_check_result.json'
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"\n[FILE] Results saved to: {output_path}")
    
    # Exit with appropriate code
    exit_code = 0 if report['summary']['passing'] else 1
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
