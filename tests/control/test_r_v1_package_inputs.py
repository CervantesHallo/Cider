import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('r_v1_package_inputs',ROOT/'engine/check-r-v1-package-inputs.py')
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(root):
    members = []
    for directory,dirs,files in os.walk(root,followlinks=False):
        for name in sorted(dirs+files):
            path = Path(directory)/name
            row = {'path':path.relative_to(root).as_posix()}
            value = path.lstat()
            if stat.S_ISLNK(value.st_mode):
                row.update(type='symlink',target=os.readlink(path))
            elif stat.S_ISDIR(value.st_mode):
                row.update(type='directory',mode='0'+format(stat.S_IMODE(value.st_mode),'o'))
            else:
                row.update(type='file',bytes=value.st_size,mode='0'+format(stat.S_IMODE(value.st_mode),'o'),sha256=sha(path))
            members.append(row)
    return members


class PackageInputTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='cider-package-input-test-')
        self.addCleanup(self.temporary.cleanup)
        self.work = Path(self.temporary.name).resolve()
        self.engine = self.work/'engine'
        self.engine.mkdir(mode=0o750)
        (self.engine/'bin').mkdir(mode=0o755)
        (self.engine/'empty').mkdir(mode=0o700)
        (self.engine/'bin/tool').write_bytes(b'bound program')
        os.chmod(self.engine/'bin/tool',0o755)
        (self.engine/'bin/tool-link').symlink_to('tool')
        self.engine_id = 'cider-r-v1-fixture-x86_64'
        self.manifest = {'id':self.engine_id,'default_eligible':False}
        (self.engine/'manifest.json').write_text(json.dumps(self.manifest))
        os.chmod(self.engine/'manifest.json',0o640)
        self.evidence = self.work/'evidence.json'
        self.evidence.write_bytes(b'{"scope":"bound"}')
        self.producer = self.work/'producer.py'
        self.producer.write_bytes(b'print(1)\n')
        self.lock = {'schema':CHECK.SCHEMA,'engineID':self.engine_id,'default_eligible':False,'evidenceBoundary':'bound-files-only','sourceClosure':'not-claimed','roots':[{'id':'stage','role':'engine','path':str(self.engine),'mode':'0750','members':inventory(self.engine)}],'evidence':[{'path':str(self.evidence),'sha256':sha(self.evidence)}],'producers':[{'path':str(self.producer),'sha256':sha(self.producer)}]}

    def invalid(self, value=None):
        with self.assertRaises((CHECK.InvalidLock,OSError,ValueError)):
            CHECK.validate(self.lock if value is None else value)

    def row(self, path):
        return next(row for row in self.lock['roots'][0]['members'] if row['path'] == path)

    def refresh_fixture_members(self):
        self.lock['roots'][0]['members'] = inventory(self.engine)

    def test_valid_complete_inventory_and_independent_references(self):
        value = CHECK.validate(self.lock)
        self.assertTrue(value['passed'])
        self.assertEqual(value['roots'][0]['members'],5)
        self.assertEqual(value['references'],{'evidence':1,'producers':1})
        self.assertEqual(value['sourceClosure'],'not-claimed')

    def test_separate_input_root_is_complete_without_claiming_source_closure(self):
        source = self.work/'input'
        source.mkdir(mode=0o700)
        (source/'bound.bin').write_bytes(b'qualified binary input')
        self.lock['roots'].append({'id':'dependency','role':'input','path':str(source),'mode':'0700','members':inventory(source)})
        value = CHECK.validate(self.lock)
        self.assertEqual(len(value['roots']),2)
        self.assertEqual(value['sourceClosure'],'not-claimed')

    def test_cli_success_is_json_and_does_not_create_files(self):
        path = self.work/'lock.json'
        path.write_text(json.dumps(self.lock))
        before = sorted(str(p.relative_to(self.work)) for p in self.work.rglob('*'))
        stdout = io.StringIO()
        original = os.open
        flags = []
        def readonly_open(name, flag, *args, **kwargs):
            flags.append(flag)
            self.assertEqual(flag & (os.O_CREAT|os.O_TRUNC|os.O_WRONLY|os.O_RDWR),0)
            return original(name,flag,*args,**kwargs)
        with contextlib.redirect_stdout(stdout),patch.object(CHECK.os,'open',side_effect=readonly_open):
            self.assertEqual(CHECK.main(['--lock',str(path),'--check-only']),0)
        self.assertTrue(json.loads(stdout.getvalue())['passed'])
        self.assertTrue(flags)
        self.assertEqual(before,sorted(str(p.relative_to(self.work)) for p in self.work.rglob('*')))

    def test_invalid_cli_and_bad_json_return_nonzero_json(self):
        path = self.work/'lock.json'
        path.write_text('{bad')
        for args in [[],['--lock',str(path)],['--lock',str(path),'--check-only']]:
            with self.subTest(args=args):
                stdout = io.StringIO()
                with contextlib.redirect_stdout(stdout):
                    self.assertNotEqual(CHECK.main(args),0)
                self.assertFalse(json.loads(stdout.getvalue())['passed'])

    def test_unknown_schema_fields_and_duplicate_json_keys(self):
        for key,value in [('schema','other'),('extra',1),('evidenceBoundary','all-system'),('sourceClosure','complete')]:
            with self.subTest(key=key):
                lock = copy.deepcopy(self.lock)
                lock[key] = value
                self.invalid(lock)
        with self.assertRaises(CHECK.InvalidLock):
            CHECK.parse_json(b'{"schema":1,"schema":2}')
        with self.assertRaises(CHECK.InvalidLock):
            CHECK.parse_json(b'{"value":NaN}')

    def test_default_must_be_literal_false(self):
        for value in [0,True,None,'false']:
            with self.subTest(value=value):
                lock = copy.deepcopy(self.lock)
                lock['default_eligible'] = value
                self.invalid(lock)

    def test_engine_id_and_manifest_bindings(self):
        for value in ['../engine','cider-cx26','cider-r-v1-UPPER',1]:
            with self.subTest(value=value):
                lock = copy.deepcopy(self.lock)
                lock['engineID'] = value
                self.invalid(lock)
        self.manifest['id'] = 'cider-r-v1-other'
        (self.engine/'manifest.json').write_text(json.dumps(self.manifest))
        self.refresh_fixture_members()
        self.invalid()

    def test_manifest_default_zero_is_rejected_even_when_hash_bound(self):
        self.manifest['default_eligible'] = 0
        (self.engine/'manifest.json').write_text(json.dumps(self.manifest))
        self.refresh_fixture_members()
        self.invalid()

    def test_manifest_must_be_present_and_ordinary(self):
        manifest = self.engine/'manifest.json'
        target = self.engine/'manifest-copy.json'
        manifest.rename(target)
        manifest.symlink_to('manifest-copy.json')
        self.refresh_fixture_members()
        self.invalid()
        manifest.unlink()
        self.refresh_fixture_members()
        self.invalid()

    def test_file_hash_size_and_mode_are_checked(self):
        for key,value in [('sha256','0'*64),('bytes',999),('mode','0644'),('sha256','-'),('bytes',True)]:
            with self.subTest(key=key,value=value):
                lock = copy.deepcopy(self.lock)
                next(row for row in lock['roots'][0]['members'] if row['path']=='bin/tool')[key] = value
                self.invalid(lock)

    def test_missing_extra_and_empty_directory_members_are_rejected(self):
        lock = copy.deepcopy(self.lock)
        lock['roots'][0]['members'].append({'path':'missing','type':'directory','mode':'0755'})
        self.invalid(lock)
        (self.engine/'new-empty').mkdir()
        self.invalid()
        (self.engine/'new-empty').rmdir()
        self.lock['roots'][0]['members'] = [row for row in self.lock['roots'][0]['members'] if row['path']!='empty']
        self.invalid()

    def test_tampered_input_does_not_refresh_lock(self):
        before = copy.deepcopy(self.lock)
        (self.engine/'bin/tool').write_bytes(b'changed')
        self.invalid()
        self.assertEqual(self.lock,before)

    def test_canonical_member_paths_and_case_aliases(self):
        for value in ['.','../tool','bin/../tool','/tool','bin//tool','bin/./tool','bin\\tool','bad\x08name']:
            with self.subTest(value=value):
                lock = copy.deepcopy(self.lock)
                lock['roots'][0]['members'][0]['path'] = value
                self.invalid(lock)
        self.lock['roots'][0]['members'].append(dict(self.row('bin/tool'),path='bin/TOOL'))
        self.invalid()

    def test_root_mode_symlink_duplicate_and_nested_roots(self):
        lock = copy.deepcopy(self.lock)
        lock['roots'][0]['mode']='0700'
        self.invalid(lock)
        alias = self.work/'root-link'
        alias.symlink_to(self.engine,target_is_directory=True)
        lock = copy.deepcopy(self.lock)
        lock['roots'][0]['path']=str(alias)
        self.invalid(lock)
        for path in [self.engine,self.engine/'bin']:
            with self.subTest(path=path):
                lock = copy.deepcopy(self.lock)
                root = copy.deepcopy(lock['roots'][0])
                root.update(id='other',role='input',path=str(path))
                lock['roots'].append(root)
                self.invalid(lock)

    def test_directory_mode_is_bound_independently_of_root_mode(self):
        os.chmod(self.engine/'bin',0o700)
        self.invalid()

    def test_root_path_case_alias_and_noncanonical_paths(self):
        for value in [str(self.engine).replace('/engine','/ENGINE'),str(self.engine)+'/../engine',str(self.engine)+'/',str(self.engine).replace('/engine','//engine')]:
            with self.subTest(value=value):
                lock = copy.deepcopy(self.lock)
                lock['roots'][0]['path']=value
                self.invalid(lock)

    def test_double_leading_slash_root_duplicate_and_nested_aliases(self):
        double = '//'+str(self.engine).lstrip('/')
        lock = copy.deepcopy(self.lock)
        lock['roots'][0]['path'] = double
        self.invalid(lock)
        for path in [self.engine,self.engine/'bin']:
            with self.subTest(path=path):
                lock = copy.deepcopy(self.lock)
                lock['roots'].append({'id':'alias','role':'input','path':'//'+str(path).lstrip('/'),'mode':'0'+format(stat.S_IMODE(path.stat().st_mode),'o'),'members':inventory(path)})
                self.invalid(lock)

    def test_double_leading_slash_references_and_lock_are_rejected(self):
        for kind in ['evidence','producers']:
            with self.subTest(kind=kind):
                lock = copy.deepcopy(self.lock)
                lock[kind][0]['path'] = '//'+lock[kind][0]['path'].lstrip('/')
                self.invalid(lock)
        path = self.work/'lock.json'
        path.write_text(json.dumps(self.lock))
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertNotEqual(CHECK.main(['--lock','//'+str(path).lstrip('/'),'--check-only']),0)
        self.assertIn('single / anchor',json.loads(stdout.getvalue())['error'])

    def test_symlink_target_mismatch_external_dangling_and_cycle(self):
        link=self.engine/'bin/tool-link'
        for target in ['../manifest.json','../../evidence.json','absent','tool-link','/etc/passwd']:
            with self.subTest(target=target):
                link.unlink()
                link.symlink_to(target)
                if target!='../manifest.json':
                    self.row('bin/tool-link')['target']=target
                self.invalid()

    def test_internal_parent_relative_symlink_is_accepted(self):
        link=self.engine/'bin/tool-link'
        link.unlink()
        link.symlink_to('../manifest.json')
        self.row('bin/tool-link')['target']='../manifest.json'
        self.assertTrue(CHECK.validate(self.lock)['passed'])

    def test_special_file_is_rejected_without_opening_it(self):
        path=self.engine/'pipe'
        os.mkfifo(path)
        self.lock['roots'][0]['members'].append({'path':'pipe','type':'file','bytes':0,'mode':'0600','sha256':hashlib.sha256(b'').hexdigest()})
        self.invalid()

    def test_evidence_and_producer_hashes_leaf_links_and_uncertain_hashes(self):
        for kind in ['evidence','producers']:
            for checksum in ['-','A'*64,'0'*64]:
                with self.subTest(kind=kind,checksum=checksum):
                    lock=copy.deepcopy(self.lock)
                    lock[kind][0]['sha256']=checksum
                    self.invalid(lock)
        alias=self.work/'producer-link'
        alias.symlink_to(self.producer)
        self.lock['producers'][0]['path']=str(alias)
        self.invalid()

    def test_reference_ancestor_symlink_is_rejected(self):
        directory=self.work/'references'
        directory.mkdir()
        file=directory/'data'
        file.write_bytes(b'bound')
        alias=self.work/'reference-alias'
        alias.symlink_to(directory,target_is_directory=True)
        self.lock['evidence'][0]={'path':str(alias/'data'),'sha256':sha(file)}
        self.invalid()

    def test_file_mutation_during_hash_is_rejected(self):
        original=CHECK.os.read
        changed=False
        def mutate(descriptor,count):
            nonlocal changed
            data=original(descriptor,count)
            if data and not changed:
                changed=True
                with (self.engine/'bin/tool').open('ab') as stream:
                    stream.write(b'after')
            return data
        with patch.object(CHECK.os,'read',side_effect=mutate):
            self.invalid()

    def test_symlink_expansion_budget_is_a_clear_failure(self):
        for index in range(CHECK.LINK_LIMIT+1):
            (self.engine/('link-'+str(index))).symlink_to('link-'+str(index+1) if index<CHECK.LINK_LIMIT else 'manifest.json')
        self.refresh_fixture_members()
        with self.assertRaisesRegex(CHECK.InvalidLock,'symlink resolution budget'):
            CHECK.validate(self.lock)


if __name__ == '__main__':
    unittest.main()
