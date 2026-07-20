import os
import re
import ast
from typing import List, Dict, Any

class RepositoryParser:
    """
    Code repository indexer.
    Parses Python, JavaScript, and TypeScript/TSX codebases to extract classes, functions, imports, and metadata.
    """
    def __init__(self, root_path: str):
        self.root_path = os.path.abspath(root_path)

    def scan_files(self) -> List[str]:
        """Collect all source code files in the directory."""
        allowed_extensions = {'.py', '.ts', '.tsx', '.js', '.jsx'}
        files_list = []
        for root, dirs, files in os.walk(self.root_path):
            # Skip virtualenv and node_modules folders
            if 'venv' in root or '.venv' in root or 'node_modules' in root or '.next' in root or 'dist' in root:
                continue
            for file in files:
                ext = os.path.splitext(file)[1]
                if ext in allowed_extensions:
                    files_list.append(os.path.join(root, file))
        return files_list

    def parse_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse source file contents and extract logical chunks."""
        ext = os.path.splitext(file_path)[1]
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return []

        rel_path = os.path.relpath(file_path, self.root_path)

        if ext == '.py':
            return self._parse_python(content, rel_path)
        else:
            return self._parse_frontend(content, rel_path, ext)

    def _parse_python(self, content: str, rel_path: str) -> List[Dict[str, Any]]:
        """Parse Python files using the standard AST module, extracting classes, functions, and imports."""
        chunks = []
        imports = []
        try:
            tree = ast.parse(content)
        except SyntaxError:
            # Fallback to simple line split if syntax error
            return [{
                "file": rel_path,
                "type": "file",
                "name": rel_path,
                "code": content,
                "start_line": 1,
                "imports": [],
                "decorators": []
            }]

        # First pass: Extract imports
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for name in node.names:
                    imports.append(name.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for name in node.names:
                    imports.append(f"{module}.{name.name}")

        # Helper to get decorators
        def get_decorators(decorator_list) -> List[str]:
            decorators = []
            for dec in decorator_list:
                if isinstance(dec, ast.Name):
                    decorators.append(dec.id)
                elif isinstance(dec, ast.Attribute) and isinstance(dec.value, ast.Name):
                    decorators.append(f"{dec.value.id}.{dec.attr}")
                elif isinstance(dec, ast.Call):
                    if isinstance(dec.func, ast.Name):
                        decorators.append(dec.func.id)
                    elif isinstance(dec.func, ast.Attribute) and isinstance(dec.func.value, ast.Name):
                        decorators.append(f"{dec.func.value.id}.{dec.func.attr}")
            return decorators

        # Second pass: Extract classes and functions
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                chunks.append({
                    "file": rel_path,
                    "type": "class",
                    "name": node.name,
                    "code": ast.get_source_segment(content, node) or "",
                    "start_line": node.lineno,
                    "imports": imports,
                    "decorators": get_decorators(node.decorator_list)
                })
            elif isinstance(node, ast.FunctionDef):
                # We index functions
                chunks.append({
                    "file": rel_path,
                    "type": "function",
                    "name": node.name,
                    "code": ast.get_source_segment(content, node) or "",
                    "start_line": node.lineno,
                    "imports": imports,
                    "decorators": get_decorators(node.decorator_list)
                })

        # Add whole file as a chunk for overall context
        chunks.append({
            "file": rel_path,
            "type": "file",
            "name": rel_path,
            "code": content,
            "start_line": 1,
            "imports": imports,
            "decorators": []
        })
        return chunks

    def _parse_frontend(self, content: str, rel_path: str, ext: str) -> List[Dict[str, Any]]:
        """Parse JS/TS/TSX files extracting imports, components, functions, and exports."""
        chunks = []
        lines = content.split('\n')

        # 1. Regex to match imports: import ... from '...' or import '...'
        import_pattern = re.compile(r'import\s+(?:[^"\';]+from\s+)?["\']([^"\']+)["\']')
        imports = []
        for line in lines:
            match = import_pattern.search(line)
            if match:
                imports.append(match.group(1))

        # 2. Regex to match React function components: 'export default function X()'
        component_pattern = re.compile(r'(?:export\s+default\s+)?function\s+(\w+)\s*\(')
        # 3. Regex to match standard arrow functions: 'const X = () =>' or 'function X()'
        func_pattern = re.compile(r'(?:const|let)\s+(\w+)\s*=\s*(?:\([^)]*\)|_)?\s*=>')

        current_name = None
        current_type = None
        current_lines = []
        start_line = 1

        for idx, line in enumerate(lines):
            line_no = idx + 1
            comp_match = component_pattern.search(line)
            func_match = func_pattern.search(line)

            if comp_match:
                # Save previous chunk
                if current_name:
                    chunks.append({
                        "file": rel_path,
                        "type": current_type,
                        "name": current_name,
                        "code": '\n'.join(current_lines),
                        "start_line": start_line,
                        "imports": imports,
                        "decorators": []
                    })
                current_name = comp_match.group(1)
                current_type = "component" if current_name[0].isupper() else "function"
                current_lines = [line]
                start_line = line_no
            elif func_match and not current_name:
                current_name = func_match.group(1)
                current_type = "component" if current_name[0].isupper() else "function"
                current_lines = [line]
                start_line = line_no
            elif current_name:
                current_lines.append(line)
            
            # Detect end of brackets or simple limits (for simplicity, we split if function gets too long)
            if current_name and len(current_lines) > 100:
                chunks.append({
                    "file": rel_path,
                    "type": current_type,
                    "name": current_name,
                    "code": '\n'.join(current_lines),
                    "start_line": start_line,
                    "imports": imports,
                    "decorators": []
                })
                current_name = None
                current_lines = []

        if current_name:
            chunks.append({
                "file": rel_path,
                "type": current_type,
                "name": current_name,
                "code": '\n'.join(current_lines),
                "start_line": start_line,
                "imports": imports,
                "decorators": []
            })

        # Add whole file as a chunk
        chunks.append({
            "file": rel_path,
            "type": "file",
            "name": rel_path,
            "code": content,
            "start_line": 1,
            "imports": imports,
            "decorators": []
        })
        return chunks
