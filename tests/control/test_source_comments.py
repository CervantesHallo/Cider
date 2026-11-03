import importlib.util
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('comment_policy', ROOT / 'scripts/check-source-comments.py')
POLICY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(POLICY)


class CommentPolicyTests(unittest.TestCase):
    def test_literal_control_byte_is_rejected_but_escape_is_preserved(self):
        bad = b"pattern = r'" + bytes([8]) + b"log (/.+)'\n"
        issues = POLICY.inspect_source(Path('probe.py'), bad)
        self.assertEqual([(issue['kind'], issue.get('byte')) for issue in issues], [('literal_control_byte', 8)])
        good = b"pattern = r'\\blog (/.+)'\n"
        self.assertEqual(POLICY.inspect_source(Path('probe.py'), good), [])
        issues = POLICY.inspect_source(Path('probe.py'), b"value = '" + bytes([127]) + b"'\n")
        self.assertEqual([(issue['kind'], issue.get('byte')) for issue in issues], [('literal_control_byte', 127)])

    def test_swift_literals_and_nested_comments(self):
        source = b'let url = #"https://example.test/*value*/"#\n/* outer /* inner */ end */\nlet value = "\\(1)"\n'
        spans = POLICY.ranges(Path('probe.swift'), source)
        self.assertEqual(len(spans), 1)
        self.assertEqual(source[spans[0][0]:spans[0][1]], b'/* outer /* inner */ end */')

    def test_machine_directives_are_narrow(self):
        self.assertEqual(POLICY.ranges(Path('Package.swift'), b'// swift-tools-version:6.0\n'), [])
        self.assertEqual(len(POLICY.ranges(Path('Other.swift'), b'// swift-tools-version:6.0\n')), 1)
        self.assertEqual(POLICY.ranges(Path('probe.py'), b'#!/usr/bin/env python3\n'), [])
        self.assertEqual(len(POLICY.ranges(Path('probe.py'), b'\n#! explanation\n')), 1)

    def test_python_docstrings_and_string_values(self):
        source = b'"""module text"""\nvalue = "# data"\ndef fn():\n    """function text"""\n    return value\n'
        self.assertEqual([kind for _, _, kind in POLICY.ranges(Path('probe.py'), source)],
                         ['module_docstring', 'docstring'])

    def test_c_strings_and_unterminated_comment(self):
        source = b'char *url = "https://example.test"; /* explanation */\n'
        self.assertEqual(len(POLICY.ranges(Path('probe.c'), source)), 1)
        with self.assertRaises(ValueError):
            POLICY.ranges(Path('probe.c'), b'/* unclosed')
        with self.assertRaises(ValueError):
            POLICY.ranges(Path('probe.c'), b'int n = 1;\n/* unclosed')
        with self.assertRaises(ValueError):
            POLICY.ranges(Path('probe.c'), b'void f(void) { /* unclosed')
        self.assertEqual(POLICY.ranges(Path('probe.cpp'), b'auto s = R"tag(/* data */)tag";'), [])

    def test_objective_cpp_is_checked(self):
        self.assertEqual(len(POLICY.ranges(Path('probe.mm'), b'// explanation\n')), 1)

    def test_batch_comment_forms(self):
        for source in [b'REM explanation\n', b'@REM explanation\n', b'echo ok & rem explanation\n', b':: explanation\n']:
            self.assertEqual(len(POLICY.ranges(Path('probe.cmd'), source)), 1)
        self.assertEqual(POLICY.ranges(Path('probe.cmd'), b'echo "a & rem value"\n'), [])
        self.assertEqual(POLICY.ranges(Path('probe.cmd'), b'echo a ^& rem value\n'), [])

    def test_python_heredoc_without_import(self):
        source = b"cat <<'PY'\n# explanation\nprint(1)\nPY\n"
        self.assertEqual(len(POLICY.ranges(Path('probe.sh'), source)), 1)

    def test_xml_comment_and_doctype(self):
        source = b'<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://example.test"><plist><!-- explanation --></plist>'
        self.assertEqual(len(POLICY.ranges(Path('probe.entitlements'), source)), 1)

    def test_patch_added_comments_and_context(self):
        context = b'--- a/probe.c\n+++ b/probe.c\n@@ -1,2 +1,3 @@\n /* historical context */\n+int n = 1;\n int value;\n'
        self.assertEqual(POLICY.patch_comments(context), [])
        added = context.replace(b'+int n = 1;', b'+int n = 1; /* new explanation */')
        self.assertEqual(len(POLICY.patch_comments(added)), 1)
        multiline = b'--- a/probe.c\n+++ b/probe.c\n@@ -1 +1,4 @@\n+/* start\n+ * explanation\n+ */\n int value;\n'
        self.assertEqual(len(POLICY.patch_comments(multiline)), 3)
        continued = b'--- a/probe.c\n+++ b/probe.c\n@@ -5,6 +5,7 @@\n  * old line5\n  * old line6\n  * old line7\n+ * new explanation\n  * old line8\n  * old line9\n  */\n'
        self.assertEqual(len(POLICY.patch_comments(continued)), 1)
        self.assertEqual(len(POLICY.patch_comments(continued.replace(b'  */\n', b'  * old line10\n'))), 1)
        for name, value in [(b'probe.py', b'# explanation'), (b'probe.sh', b'# explanation'),
                            (b'probe.swift', b'// explanation')]:
            patch = b'--- a/' + name + b'\n+++ b/' + name + b'\n@@ -0,0 +1 @@\n+' + value + b'\n'
            self.assertEqual(len(POLICY.patch_comments(patch)), 1)
        for name, value in [(b'probe.py', b'#!/usr/bin/env python3'),
                            (b'Package.swift', b'// swift-tools-version:6.0')]:
            first = b'--- /dev/null\n+++ b/' + name + b'\n@@ -0,0 +1 @@\n+' + value + b'\n'
            self.assertEqual(POLICY.patch_comments(first), [])
            self.assertEqual(len(POLICY.patch_comments(first.replace(b'+1 @@', b'+5 @@'))), 1)

    def test_patch_baseline_permits_history_and_rejects_new_comments(self):
        original = b'--- a/probe.c\n+++ b/probe.c\n@@ -1 +1,2 @@\n+/* historical */\n int value;\n'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            target = root / 'probe.patch'
            baseline = {'patches': {'probe.patch': {'sha256': hashlib.sha256(original).hexdigest(),
                        'commentFragments': [value for _, value in POLICY.patch_comments(original)]}}}
            (root / 'scripts/source-comment-patch-baseline.json').write_text(json.dumps(baseline))
            with patch.object(POLICY.subprocess, 'check_output', return_value=b'probe.patch\0'):
                target.write_bytes(original)
                self.assertEqual(POLICY.check_patches(root), [])
                target.write_bytes(original.replace(b' int value;', b'+int extra;\n int value;'))
                self.assertEqual(POLICY.check_patches(root), [])
                target.write_bytes(original.replace(b' int value;', b'+/* new */\n int value;'))
                self.assertEqual(len(POLICY.check_patches(root)), 1)
                target.write_bytes(original.replace(b' int value;', b'+/* historical */\n int value;'))
                self.assertEqual(len(POLICY.check_patches(root)), 1)


if __name__ == '__main__':
    unittest.main()
