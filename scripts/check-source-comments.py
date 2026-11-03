#!/usr/bin/env python3
import argparse
import ast
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tokenize

from tree_sitter_language_pack import get_parser


LANGUAGES = {'.swift': 'swift', '.c': 'c', '.h': 'c', '.inc': 'c',
             '.cpp': 'cpp', '.cc': 'cpp', '.hpp': 'cpp', '.m': 'objc', '.mm': 'objc',
             '.sh': 'bash', '.ps1': 'powershell',
             '.yml': 'yaml', '.yaml': 'yaml', '.vcxproj': 'xml',
             '.entitlements': 'xml', '.html': 'html'}


def walk(node):
    yield node
    for child in node.children:
        yield from walk(child)


def directive(path, start, value):
    return start == 0 and (value.startswith(b'#!') or
        (path.name == 'Package.swift' and
         re.fullmatch(rb'// swift-tools-version:[ \t]*[0-9]+\.[0-9]+(?:\.[0-9]+)?[ \t]*', value)))


def python_ranges(data):
    source = data.decode('utf-8')
    lines = source.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line.encode('utf-8')))
    ranges = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            row, col = token.start
            end_row, end_col = token.end
            start = offsets[row - 1] + len(lines[row - 1][:col].encode('utf-8'))
            end = offsets[end_row - 1] + len(lines[end_row - 1][:end_col].encode('utf-8'))
            ranges.append((start, end, 'comment'))
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.body and isinstance(node.body[0], ast.Expr):
                value = node.body[0].value
                if isinstance(value, ast.Constant) and isinstance(value.value, str):
                    ranges.append((offsets[value.lineno - 1] + value.col_offset,
                                   offsets[value.end_lineno - 1] + value.end_col_offset,
                                   'module_docstring' if isinstance(node, ast.Module) else 'docstring'))
    return sorted(ranges)


def c_ranges(data):
    logical = bytearray()
    positions = []
    i = 0
    while i < len(data):
        if data[i:i+2] == b'\\\n':
            i += 2
        elif data[i:i+3] == b'\\\r\n':
            i += 3
        else:
            positions.append(i)
            logical.append(data[i])
            i += 1
    text = bytes(logical)
    found = []
    i = 0
    while i < len(text):
        if text[i:i+2] == b'*/':
            raise ValueError('Unmatched C-family comment terminator')
        elif text[i:i+2] in (b'//', b'/*'):
            start = i
            if text[i:i+2] == b'//':
                end = text.find(b'\n', i + 2)
                i = len(text) if end < 0 else end
            else:
                end = text.find(b'*/', i + 2)
                if end < 0:
                    raise ValueError('Unterminated C-family comment')
                i = end + 2
            found.append((positions[start], positions[i-1] + 1, 'comment'))
        elif text[i:i+2] == b'R"' and (i == 0 or not chr(text[i-1]).isalnum()):
            opening = text.find(b'(', i + 2, i + 19)
            if opening < 0:
                i += 1
                continue
            delimiter = text[i+2:opening]
            end = text.find(b')' + delimiter + b'"', opening + 1)
            if end < 0:
                raise ValueError('Unterminated C++ raw string')
            i = end + len(delimiter) + 2
        elif text[i:i+1] in (b'"', b"'"):
            quote = text[i]
            i += 1
            while i < len(text):
                if text[i] == 92:
                    i += 2
                elif text[i] == quote:
                    i += 1
                    break
                else:
                    i += 1
        else:
            i += 1
    return found


def batch_ranges(data):
    found = []
    offset = 0
    for line in data.splitlines(keepends=True):
        i = 0
        quoted = False
        command_start = True
        while i < len(line):
            if line[i] == 94:
                i += 2
                command_start = False
                continue
            if line[i] == 34:
                quoted = not quoted
                command_start = False
            elif not quoted and line[i] in (38, 124):
                command_start = True
            elif not quoted and command_start:
                match = re.match(rb'(?i)@?(?:rem(?=[ \t\r\n]|$)|::)', line[i:])
                if match:
                    found.append((offset+i, offset+len(line.rstrip(b'\r\n')), 'comment'))
                    break
                if line[i] not in (32, 9):
                    command_start = False
            i += 1
        offset += len(line)
    return found


def ranges(path, data):
    if path.suffix == '.py':
        found = python_ranges(data)
    elif path.suffix in ('.c', '.h', '.inc', '.cpp', '.cc', '.hpp', '.m', '.mm'):
        found = c_ranges(data)
    elif path.suffix == '.cmd':
        found = batch_ranges(data)
    elif path.suffix in LANGUAGES:
        language = LANGUAGES[path.suffix]
        tree = get_parser(language).parse(data)
        found = [(node.start_byte, node.end_byte, 'comment') for node in walk(tree.root_node)
                 if node.type.lower() in ('comment', 'multiline_comment', 'block_comment', 'line_comment')]
        if language == 'bash':
            for node in walk(tree.root_node):
                if node.type != 'heredoc_body':
                    continue
                body = data[node.start_byte:node.end_byte]
                opener = data[node.parent.start_byte:node.start_byte]
                if re.search(rb"<<-?\s*['\"]?(?:SWIFT)['\"]?\s*$", opener) or re.search(rb'(?m)^import (?:Foundation|AppKit|Darwin)\b', body):
                    found.extend((node.start_byte + a, node.start_byte + b, kind)
                                 for a, b, kind in ranges(Path('embedded.swift'), body))
                elif re.search(rb"<<-?\s*['\"]?(?:PY|PYTHON)['\"]?\s*$", opener) or re.search(rb'(?m)^(?:import |from [\w.]+ import )', body):
                    found.extend((node.start_byte + a, node.start_byte + b, kind)
                                 for a, b, kind in python_ranges(body))
    elif path.suffix in ('.cmd', '.spec') or path.name == '.gitignore':
        found = []
        offset = 0
        for line in data.splitlines(keepends=True):
            pattern = rb'(?i)(?:^[ \t]*@?(?:rem(?:[ \t]|$)|::)|&[ \t]*@?rem(?:[ \t]|$))' if path.suffix == '.cmd' else rb'^[ \t]*#'
            match = re.search(pattern, line)
            if match:
                found.append((offset + match.start(), offset + len(line.rstrip(b'\r\n')), 'comment'))
            offset += len(line)
    else:
        return []
    return [(a, b, kind) for a, b, kind in found if not directive(path, a, data[a:b])]


def sources(root):
    tracked = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=root).split(b'\0')
    for name in tracked:
        if not name:
            continue
        path = Path(name.decode('utf-8'))
        if path.parts[0] == 'docs' or 'results' in path.parts:
            continue
        if path.suffix in LANGUAGES or path.suffix in ('.py', '.cmd', '.spec') or path.name == '.gitignore':
            yield path


def patch_comments(data):
    comments = []
    lines = data.splitlines(keepends=True)
    target = Path('patch.c')
    i = 0
    while i < len(lines):
        if lines[i].startswith(b'+++ '):
            name = lines[i][4:].decode().strip().split('\t', 1)[0]
            target = Path(name[2:] if name.startswith('b/') else name)
        if not lines[i].startswith(b'@@ '):
            i += 1
            continue
        header = re.match(rb'^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', lines[i])
        if header is None:
            raise ValueError('Invalid unified patch hunk')
        target_line = int(header.group(1))
        i += 1
        body = bytearray()
        added = []
        while i < len(lines) and lines[i][:1] in (b' ', b'+', b'-', b'\\') and not lines[i].startswith((b'--- ', b'+++ ')):
            if lines[i][:1] in (b' ', b'+'):
                start = len(body)
                body.extend(lines[i][1:])
                if lines[i].startswith(b'+'):
                    added.append((start, len(body), i + 1, target_line))
                target_line += 1
            i += 1
        language = 'python' if target.suffix == '.py' else LANGUAGES.get(target.suffix)
        if 'Makefile' in target.name:
            language = 'make'
        if language and language not in ('c', 'cpp', 'objc'):
            tree = get_parser(language).parse(bytes(body))
            spans = [(node.start_byte, node.end_byte, 'comment') for node in walk(tree.root_node)
                     if node.type.lower() in ('comment', 'multiline_comment', 'block_comment', 'line_comment')
                     or (language == 'python' and node.type == 'string' and node.parent.type == 'expression_statement')]
        elif target.suffix in ('.cmd', '.spec'):
            spans = ranges(target, bytes(body))
        else:
            nonblank = [line.lstrip() for line in bytes(body).splitlines() if line.strip()]
            prefix = b'/*\n' if nonblank and all(line.startswith(b'*') for line in nonblank) else b''
            suffix = b''
            for attempt in range(3):
                try:
                    spans = [(max(0, a-len(prefix)), min(len(body), b-len(prefix)), kind)
                             for a, b, kind in c_ranges(prefix + bytes(body) + suffix)]
                    break
                except ValueError as error:
                    if str(error) == 'Unterminated C-family comment' and not suffix:
                        suffix = b'\n*/'
                    elif str(error) == 'Unmatched C-family comment terminator' and not prefix:
                        prefix = b'/*\n'
                    else:
                        raise
            else:
                raise ValueError('Cannot determine patch comment context')
        for start, end, _ in spans:
            for a, b, line, number in added:
                if start < b and a < end:
                    if number == 1 and directive(target, 0, bytes(body[a:b]).rstrip(b'\r\n')):
                        continue
                    value = bytes(body[max(start, a):min(end, b)]).strip()
                    if value:
                        comments.append((line, hashlib.sha256(value).hexdigest()))
    return comments


def check_patches(root):
    baseline = json.loads((root / 'scripts/source-comment-patch-baseline.json').read_text())['patches']
    paths = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z', '--', '*.patch'], cwd=root).split(b'\0')
    violations = []
    for value in paths:
        if not value:
            continue
        path = value.decode()
        data = (root / path).read_bytes()
        recorded = baseline.get(path, {})
        if hashlib.sha256(data).hexdigest() == recorded.get('sha256'):
            continue
        allowed = Counter(recorded.get('commentFragments', []))
        for line, digest in patch_comments(data):
            if allowed[digest]:
                allowed[digest] -= 1
            else:
                violations.append({'path': path, 'line': line, 'kind': 'new_patch_comment'})
    return violations


def inspect_source(path, data):
    violations = []
    line = 1
    for value in data:
        if (value < 32 and value not in (9, 10, 13)) or value == 127:
            violations.append({'path': str(path), 'line': line,
                               'kind': 'literal_control_byte', 'byte': value})
        if value == 10:
            line += 1
    for start, end, kind in ranges(path, data):
        violations.append({'path': str(path), 'line': data[:start].count(b'\n') + 1, 'kind': kind})
    return violations


def main():
    parser = argparse.ArgumentParser(description='Reject explanatory comments, docstrings and literal control bytes in maintained source files.')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--source', type=Path, action='append')
    args = parser.parse_args()
    violations = []
    count = 0
    for path in args.source if args.source else sources(args.root):
        count += 1
        data = (args.root / path).read_bytes()
        violations.extend(inspect_source(path, data))
    if not args.source:
        violations.extend(check_patches(args.root))
    print(json.dumps({'files': count, 'violations': violations, 'passed': not violations}, ensure_ascii=False))
    raise SystemExit(bool(violations))


if __name__ == '__main__':
    main()
