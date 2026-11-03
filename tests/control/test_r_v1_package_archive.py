import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import tarfile
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('r_v1_package_archive',ROOT/'engine/archive-r-v1-package.py')
ARCHIVE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ARCHIVE)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(root):
    rows=[]
    for directory,dirs,files in os.walk(root,followlinks=False):
        for name in sorted(dirs+files):
            path=Path(directory)/name
            actual=path.lstat()
            row={'path':path.relative_to(root).as_posix()}
            if stat.S_ISDIR(actual.st_mode):
                row.update(type='directory',mode='0'+format(stat.S_IMODE(actual.st_mode),'o'))
            elif stat.S_ISLNK(actual.st_mode):
                row.update(type='symlink',target=os.readlink(path))
            else:
                row.update(type='file',bytes=actual.st_size,mode='0'+format(stat.S_IMODE(actual.st_mode),'o'),sha256=sha(path))
            rows.append(row)
    return rows


class PackageArchiveTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory(prefix='cider-package-archive-test-')
        self.addCleanup(temporary.cleanup)
        self.work=Path(temporary.name).resolve()
        self.engine=self.work/'engine'
        self.engine.mkdir(mode=0o750)
        (self.engine/'bin').mkdir(mode=0o755)
        (self.engine/'bin/tool').write_bytes(b'bound executable\n')
        os.chmod(self.engine/'bin/tool',0o755)
        (self.engine/'bin/alias').symlink_to('tool')
        self.engine_id='cider-r-v1-archive-fixture-x86_64'
        (self.engine/'manifest.json').write_text(json.dumps({'id':self.engine_id,'default_eligible':False}))
        os.chmod(self.engine/'manifest.json',0o640)
        self.input=self.work/'binary-input'
        self.input.mkdir(mode=0o700)
        (self.input/'dependency').write_bytes(b'qualified bytes')
        self.evidence=self.work/'evidence.json'
        self.evidence.write_bytes(b'{"scope":"bound"}')
        self.producer=self.work/'producer.py'
        self.producer.write_bytes(b'print(1)\n')
        self.lock={'schema':'cider.r-v1-package-input-lock/v1','engineID':self.engine_id,'default_eligible':False,'evidenceBoundary':'bound-files-only','sourceClosure':'not-claimed','roots':[{'id':'engine','role':'engine','path':str(self.engine),'mode':'0750','members':inventory(self.engine)},{'id':'binary','role':'input','path':str(self.input),'mode':'0700','members':inventory(self.input)}],'evidence':[{'path':str(self.evidence),'sha256':sha(self.evidence)}],'producers':[{'path':str(self.producer),'sha256':sha(self.producer)}]}
        self.lock_path=self.work/'lock.json'
        self.save_lock()
        self.output=self.work/'package.tar.xz'

    def save_lock(self):
        self.lock_path.write_text(json.dumps(self.lock))

    def refresh_fixture(self):
        self.lock['roots'][0]['members']=inventory(self.engine)
        self.save_lock()

    def run_archive(self,output=None):
        stdout=io.StringIO()
        with contextlib.redirect_stdout(stdout),patch.object(ARCHIVE,'free_bytes',return_value=100*1024**3):
            code=ARCHIVE.main(['--lock',str(self.lock_path),'--output',str(self.output if output is None else output)])
        return code,json.loads(stdout.getvalue())

    def test_valid_archive_fixed_headers_members_and_bound_result(self):
        code,result=self.run_archive()
        self.assertEqual(code,0,result)
        self.assertTrue(result['passed'])
        self.assertEqual(result['lockSHA256'],sha(self.lock_path))
        self.assertEqual(result['checkerSHA256'],ARCHIVE.CHECKER_SHA256)
        self.assertEqual(result['archive']['sha256'],sha(self.output))
        self.assertEqual(result['sourceClosure'],'not-claimed')
        self.assertFalse(Path(result['partial']).exists())
        with tarfile.open(self.output,'r:xz') as archive:
            members=archive.getmembers()
            expected=[self.engine_id]+[self.engine_id+'/'+row['path'] for row in sorted(self.lock['roots'][0]['members'],key=lambda row:row['path'])]
            self.assertEqual([row.name for row in members],expected)
            self.assertEqual(members[0].mode,0o750)
            for row in members:
                self.assertEqual((row.uid,row.gid,row.uname,row.gname,row.mtime),(0,0,'','',0))
            self.assertNotIn(self.engine_id+'/dependency',expected)
            self.assertEqual(archive.extractfile(self.engine_id+'/bin/tool').read(),b'bound executable\n')

    def test_deterministic_bytes_for_same_lock(self):
        first,result=self.run_archive()
        second,other=self.run_archive(self.work/'second.tar.xz')
        self.assertEqual((first,second),(0,0),(result,other))
        self.assertEqual(sha(self.output),sha(self.work/'second.tar.xz'))

    def test_missing_tampered_input_and_bad_reference_create_no_partial(self):
        for kind in ['missing','tampered','producer']:
            with self.subTest(kind=kind):
                source=self.engine/'bin/tool'
                original=source.read_bytes()
                producer=self.producer.read_bytes()
                if kind=='missing':source.unlink()
                elif kind=='tampered':source.write_bytes(b'changed')
                else:self.producer.write_bytes(b'changed')
                code,result=self.run_archive()
                self.assertNotEqual(code,0)
                self.assertFalse(self.output.exists())
                self.assertFalse(self.output.with_name(self.output.name+'.partial').exists())
                source.write_bytes(original)
                os.chmod(source,0o755)
                self.producer.write_bytes(producer)

    def test_default_and_engine_id_mismatch_create_no_output(self):
        for key,value in [('default_eligible',0),('default_eligible',True),('engineID','cider-r-v1-other')]:
            with self.subTest(key=key,value=value):
                lock=copy.deepcopy(self.lock)
                lock[key]=value
                self.lock_path.write_text(json.dumps(lock))
                code,result=self.run_archive()
                self.assertNotEqual(code,0)
                self.assertFalse(result.get('partialCreated',False))

    def test_existing_output_or_partial_is_never_replaced(self):
        for target in [self.output,self.output.with_name(self.output.name+'.partial')]:
            with self.subTest(target=target):
                target.write_bytes(b'keep original')
                code,result=self.run_archive()
                self.assertNotEqual(code,0)
                self.assertEqual(target.read_bytes(),b'keep original')
                target.unlink()

    def test_unsafe_output_roots_references_and_double_anchor_are_rejected(self):
        for output in [self.engine/'new.tar.xz',self.input/'new.tar.xz','//'+str(self.output).lstrip('/')]:
            with self.subTest(output=output):
                code,result=self.run_archive(output)
                self.assertNotEqual(code,0)
                self.assertFalse(result.get('partialCreated',False))
        reference=self.work/'evidence.tar.xz'
        self.evidence.rename(reference)
        self.lock['evidence'][0]['path']=str(reference)
        self.save_lock()
        code,result=self.run_archive(reference)
        self.assertNotEqual(code,0)
        self.assertEqual(reference.read_bytes(),b'{"scope":"bound"}')

    def test_output_parent_symlink_and_leaf_symlink_are_rejected(self):
        alias=self.work/'output-parent'
        alias.symlink_to(self.work,target_is_directory=True)
        code,result=self.run_archive(alias/'new.tar.xz')
        self.assertNotEqual(code,0)
        self.output.symlink_to(self.evidence)
        code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertEqual(self.evidence.read_bytes(),b'{"scope":"bound"}')

    def test_external_dangling_and_special_members_fail_before_output(self):
        link=self.engine/'bin/alias'
        for target in ['../../evidence.json','missing']:
            with self.subTest(target=target):
                link.unlink()
                link.symlink_to(target)
                self.refresh_fixture()
                code,result=self.run_archive()
                self.assertNotEqual(code,0)
                self.assertFalse(result.get('partialCreated',False))
        link.unlink()
        link.symlink_to('tool')
        self.refresh_fixture()
        os.mkfifo(self.engine/'pipe')
        self.lock['roots'][0]['members'].append({'path':'pipe','type':'file','bytes':0,'mode':'0600','sha256':hashlib.sha256(b'').hexdigest()})
        self.save_lock()
        code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertFalse(result.get('partialCreated',False))

    def test_appledouble_is_rejected_even_when_fully_bound(self):
        (self.engine/'._tool').write_bytes(b'metadata')
        self.refresh_fixture()
        code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertIn('Apple metadata',result['error']['message'])
        self.assertFalse(result.get('partialCreated',False))

    def test_pax_unicode_long_paths_and_linkpath_are_exact(self):
        directory=self.engine/('d'*110)
        directory.mkdir(mode=0o755)
        (directory/'文本').write_bytes(b'UTF8 fixture')
        (self.engine/'long-alias').symlink_to('d'*110+'/文本')
        self.refresh_fixture()
        code,result=self.run_archive()
        self.assertEqual(code,0,result)
        with tarfile.open(self.output,'r:xz') as archive:
            for member in archive.getmembers():
                self.assertLessEqual(set(member.pax_headers),{'path','linkpath','size'})

    def test_directory_pax_boundaries_include_tarfile_trailing_slash(self):
        names=[]
        for length in [99,100,101]:
            name=str(length)+'d'*(length-len(self.engine_id)-1-len(str(length)))
            self.assertEqual(len(self.engine_id+'/'+name),length)
            (self.engine/name).mkdir(mode=0o755)
            names.append(name)
        unicode_name='文'*60
        (self.engine/unicode_name).mkdir(mode=0o755)
        self.refresh_fixture()
        code,result=self.run_archive()
        self.assertEqual(code,0,result)
        with tarfile.open(self.output,'r:xz') as archive:
            for length,name in zip([99,100,101],names):
                member=archive.getmember(self.engine_id+'/'+name)
                self.assertEqual(member.pax_headers,{} if length==99 else {'path':self.engine_id+'/'+name+'/'})
            self.assertEqual(archive.getmember(self.engine_id+'/'+unicode_name).pax_headers,{'path':self.engine_id+'/'+unicode_name+'/'})

    def test_insufficient_storage_creates_no_partial(self):
        result={'passed':False}
        with patch.object(ARCHIVE,'free_bytes',return_value=ARCHIVE.RESERVE):
            with self.assertRaisesRegex(ValueError,'peak plus20GiB'):
                ARCHIVE.create_archive(self.lock_path,str(self.output),result)
        self.assertFalse(result.get('partialCreated',False))

    def test_write_failure_preserves_named_partial_and_never_final(self):
        result={'passed':False}
        with patch.object(ARCHIVE,'free_bytes',return_value=100*1024**3),patch.object(ARCHIVE.VerifiedReader,'read',side_effect=OSError('injected read failure')):
            with self.assertRaises(OSError):
                ARCHIVE.create_archive(self.lock_path,str(self.output),result)
        self.assertFalse(self.output.exists())
        self.assertTrue(result['partialRetained'])
        self.assertTrue(Path(result['partial']).exists())

    def test_reserve_drop_during_write_keeps_partial_and_fails(self):
        calls=[0]
        def shrinking_free(directory):
            calls[0]+=1
            return 100*1024**3 if calls[0]==1 else ARCHIVE.RESERVE
        result={'passed':False}
        with patch.object(ARCHIVE,'free_bytes',side_effect=shrinking_free):
            with self.assertRaisesRegex(ValueError,'reserve reached'):
                ARCHIVE.create_archive(self.lock_path,str(self.output),result)
        self.assertGreater(calls[0],1)
        self.assertTrue(result['partialRetained'])
        self.assertFalse(self.output.exists())

    def test_reserve_drop_after_readback_prevents_publication(self):
        original=ARCHIVE.verify_archive
        completed=[False]
        def readback(*args):
            result=original(*args)
            completed[0]=True
            return result
        result={'passed':False}
        with patch.object(ARCHIVE,'free_bytes',side_effect=lambda directory:ARCHIVE.RESERVE-1 if completed[0] else 100*1024**3),patch.object(ARCHIVE,'verify_archive',side_effect=readback):
            with self.assertRaisesRegex(ValueError,'before publication'):
                ARCHIVE.create_archive(self.lock_path,str(self.output),result)
        self.assertFalse(self.output.exists())
        self.assertTrue(result['partialRetained'])

    def test_reserve_drop_after_input_revalidation_prevents_publication(self):
        checker=ARCHIVE.load_checker()
        original=checker.validate
        validations=[0]
        def validate(value):
            result=original(value)
            validations[0]+=1
            return result
        result={'passed':False}
        with patch.object(checker,'validate',side_effect=validate),patch.object(ARCHIVE,'load_checker',return_value=checker),patch.object(ARCHIVE,'free_bytes',side_effect=lambda directory:ARCHIVE.RESERVE-1 if validations[0]>=2 else 100*1024**3):
            with self.assertRaisesRegex(ValueError,'before publication'):
                ARCHIVE.create_archive(self.lock_path,str(self.output),result)
        self.assertEqual(validations[0],2)
        self.assertFalse(self.output.exists())
        self.assertTrue(result['partialRetained'])

    def test_final_reserve_exact_boundary_passes_and_is_recorded(self):
        original=ARCHIVE.verify_archive
        completed=[False]
        def readback(*args):
            result=original(*args)
            completed[0]=True
            return result
        result={'passed':False}
        with patch.object(ARCHIVE,'free_bytes',side_effect=lambda directory:ARCHIVE.RESERVE if completed[0] else 100*1024**3),patch.object(ARCHIVE,'verify_archive',side_effect=readback):
            ARCHIVE.create_archive(self.lock_path,str(self.output),result)
        self.assertTrue(result['passed'])
        self.assertEqual(result['storage']['freeBeforePublicationBytes'],ARCHIVE.RESERVE)
        self.assertEqual(result['storage']['freeAfterBytes'],ARCHIVE.RESERVE)

    def test_post_publication_reserve_drop_rolls_back_owned_final(self):
        result={'passed':False}
        def free(directory):
            return ARCHIVE.RESERVE-1 if self.output.exists() else 100*1024**3
        with patch.object(ARCHIVE,'free_bytes',side_effect=free):
            with self.assertRaisesRegex(ValueError,'after publication'):
                ARCHIVE.create_archive(self.lock_path,str(self.output),result)
        self.assertFalse(result['passed'])
        self.assertTrue(result['partialRetained'])
        self.assertFalse(self.output.exists())

    def test_file_changes_after_initial_checker_are_detected_during_archive(self):
        original=ARCHIVE.add_member
        changed=[False]
        def mutate(checker,archive,root,row,engine_id):
            if row['path']=='bin/tool' and not changed[0]:
                (self.engine/'bin/tool').write_bytes(b'changed after check')
                changed[0]=True
            return original(checker,archive,root,row,engine_id)
        with patch.object(ARCHIVE,'add_member',side_effect=mutate):
            code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertTrue(result['partialRetained'])
        self.assertFalse(self.output.exists())

    def test_checker_source_hash_mismatch_fails_before_output(self):
        with patch.object(ARCHIVE,'CHECKER_SHA256','0'*64):
            code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertFalse(result.get('partialCreated',False))

    def test_publish_collision_keeps_foreign_final_and_own_partial(self):
        original=ARCHIVE.publish
        def collide(directory,partial,output,descriptor):
            self.output.write_bytes(b'foreign output')
            return original(directory,partial,output,descriptor)
        with patch.object(ARCHIVE,'publish',side_effect=collide):
            code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertEqual(self.output.read_bytes(),b'foreign output')
        self.assertTrue(result['partialRetained'])

    def test_replaced_partial_is_never_unlinked_or_published(self):
        original=ARCHIVE.publish
        moved=self.work/'moved-owned.partial'
        def replace_partial(directory,partial,output,descriptor):
            os.rename(partial,moved.name,src_dir_fd=directory,dst_dir_fd=directory)
            (self.work/partial).write_bytes(b'foreign partial')
            return original(directory,partial,output,descriptor)
        with patch.object(ARCHIVE,'publish',side_effect=replace_partial):
            code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertEqual(self.output.with_name(self.output.name+'.partial').read_bytes(),b'foreign partial')
        self.assertTrue(moved.is_file())
        self.assertFalse(self.output.exists())
        self.assertFalse(result['partialRetained'])

    def test_publish_post_link_failure_restores_partial_and_removes_owned_final(self):
        original=ARCHIVE.os.fsync
        def failing_fsync(descriptor):
            if stat.S_ISDIR(os.fstat(descriptor).st_mode):raise OSError('injected directory fsync failure')
            return original(descriptor)
        with patch.object(ARCHIVE.os,'fsync',side_effect=failing_fsync):
            code,result=self.run_archive()
        self.assertNotEqual(code,0)
        self.assertTrue(result['partialRetained'])
        self.assertFalse(self.output.exists())

    def test_unexpected_pax_and_extra_member_readback_fail(self):
        checker=ARCHIVE.load_checker()
        rows=ARCHIVE.archive_rows(checker,self.lock['roots'][0],self.engine_id)
        for kind in ['pax','extra']:
            with self.subTest(kind=kind):
                fixture=self.work/(kind+'.tar.xz')
                with tarfile.open(fixture,'w:xz',format=tarfile.PAX_FORMAT) as archive:
                    for row in rows:
                        info=ARCHIVE.tar_info(checker,self.engine_id,row)
                        if kind=='pax' and row['path']=='':info.pax_headers={'comment':'unrequested'}
                        archive.addfile(info,io.BytesIO((self.engine/row['path']).read_bytes()) if row['type']=='file' else None)
                    if kind=='extra':archive.addfile(tarfile.TarInfo(self.engine_id+'/extra'))
                descriptor=os.open(fixture,os.O_RDONLY)
                try:
                    with self.assertRaises(ValueError):ARCHIVE.verify_archive(checker,descriptor,rows,self.engine_id)
                finally:os.close(descriptor)


if __name__ == '__main__':
    unittest.main()
