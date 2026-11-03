import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path
import stat
import sys
import tarfile
import types


CHECKER_PATH = Path(__file__).resolve().with_name('check-r-v1-package-inputs.py')
CHECKER_SHA256 = '5daaba197561862206d89a6c87965019df6d50a93d2c4b9640653078f70fb672'
CHUNK = 1024**2
LOCK_LIMIT = 8*1024**2
RESERVE = 20*1024**3
MARGIN = 1024**3
MEMORY_ESTIMATE = 256*1024**2
XZ_PRESET = 3


def require(value, message):
    if not value:
        raise ValueError(message)


def load_checker():
    descriptor = os.open(CHECKER_PATH,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        before = os.fstat(descriptor)
        require(stat.S_ISREG(before.st_mode) and before.st_size <= CHUNK,'checker source type/size invalid')
        data = b''
        while len(data) <= CHUNK:
            chunk = os.read(descriptor,CHUNK)
            if not chunk:
                break
            data += chunk
        after = os.fstat(descriptor)
        require((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns) == (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'checker source changed while reading')
        require(len(data) == before.st_size and hashlib.sha256(data).hexdigest() == CHECKER_SHA256,'reviewed checker source SHA256 differs')
    finally:
        os.close(descriptor)
    module = types.ModuleType('cider_reviewed_package_input_checker')
    module.__file__ = str(CHECKER_PATH)
    exec(compile(data,str(CHECKER_PATH),'exec'),module.__dict__)
    return module


def free_bytes(directory):
    value = os.fstatvfs(directory)
    return value.f_bavail*value.f_frsize


def inode(value):
    return value.st_dev,value.st_ino


def named_identity(directory,name):
    try:
        return os.stat(name,dir_fd=directory,follow_symlinks=False)
    except FileNotFoundError:
        return None


def owned(directory,name,descriptor):
    value = named_identity(directory,name)
    return value is not None and stat.S_ISREG(value.st_mode) and inode(value) == inode(os.fstat(descriptor))


def open_parent(root,relative):
    descriptor = os.dup(root)
    try:
        for part in Path(relative).parts[:-1]:
            child = os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def archive_rows(checker,root,engine_id):
    members = checker.member_schema(root['members'])
    require(len(members) <= 50000,'archive engine member budget exceeded')
    rows = [dict(path='',type='directory',mode=root['mode'])]
    for path in sorted(members):
        row = dict(members[path])
        for part in Path(path).parts:
            require(not part.startswith('._') and part not in ('__MACOSX','.DS_Store'),'Apple metadata member refused: '+path)
        path.encode('utf-8')
        if row['type'] == 'symlink':
            row['target'].encode('utf-8')
        rows.append(row)
    return rows


def tar_info(checker,engine_id,row):
    name = engine_id+('/'+row['path'] if row['path'] else '')
    value = tarfile.TarInfo(name)
    value.uid = 0
    value.gid = 0
    value.uname = ''
    value.gname = ''
    value.mtime = 0
    value.devmajor = 0
    value.devminor = 0
    kind = row['type']
    value.mode = checker.mode(row['mode'],name) if kind != 'symlink' else 0o777
    value.size = row['bytes'] if kind == 'file' else 0
    value.type = {'file':tarfile.REGTYPE,'directory':tarfile.DIRTYPE,'symlink':tarfile.SYMTYPE}[kind]
    value.linkname = row['target'] if kind == 'symlink' else ''
    return value


class BudgetWriter:
    def __init__(self,stream,directory,maximum):
        self.stream = stream
        self.directory = directory
        self.maximum = maximum
        self.bytes = 0

    def write(self,data):
        require(self.bytes+len(data) <= self.maximum,'compressed archive output budget exceeded')
        require(free_bytes(self.directory) >= RESERVE+len(data),'20GiB output filesystem reserve reached')
        count = self.stream.write(data)
        require(count == len(data),'short archive write')
        self.bytes += count
        return count

    def flush(self):
        self.stream.flush()


class VerifiedReader:
    def __init__(self,descriptor):
        self.descriptor = descriptor
        self.checksum = hashlib.sha256()
        self.bytes = 0

    def read(self,count):
        require(type(count) is int and 0 <= count <= CHUNK,'unbounded source read refused')
        data = os.read(self.descriptor,count)
        self.bytes += len(data)
        self.checksum.update(data)
        return data


def add_member(checker,archive,root,row,engine_id):
    info = tar_info(checker,engine_id,row)
    if not row['path']:
        require(stat.S_IMODE(os.fstat(root).st_mode) == info.mode,'engine root mode changed')
        archive.addfile(info)
        return
    parent = open_parent(root,row['path'])
    name = Path(row['path']).name
    try:
        before = os.stat(name,dir_fd=parent,follow_symlinks=False)
        kind = row['type']
        if kind == 'file':
            require(stat.S_ISREG(before.st_mode),'archive source file type changed: '+row['path'])
            descriptor = os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
            try:
                opened = os.fstat(descriptor)
                require(checker.identity(before) == checker.identity(opened),'archive source identity changed: '+row['path'])
                require(opened.st_size == row['bytes'] and stat.S_IMODE(opened.st_mode) == info.mode,'archive source size/mode changed: '+row['path'])
                reader = VerifiedReader(descriptor)
                archive.addfile(info,reader)
                require(not os.read(descriptor,1),'archive source grew: '+row['path'])
                require(reader.bytes == row['bytes'] and reader.checksum.hexdigest() == row['sha256'],'archive source SHA256 changed: '+row['path'])
                require(checker.identity(os.fstat(descriptor)) == checker.identity(opened) and checker.identity(os.stat(name,dir_fd=parent,follow_symlinks=False)) == checker.identity(opened),'archive source changed during read: '+row['path'])
            finally:
                os.close(descriptor)
        elif kind == 'directory':
            require(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode) == info.mode,'archive directory binding changed: '+row['path'])
            archive.addfile(info)
            require(checker.identity(os.stat(name,dir_fd=parent,follow_symlinks=False)) == checker.identity(before),'archive directory changed: '+row['path'])
        else:
            require(stat.S_ISLNK(before.st_mode) and os.readlink(name,dir_fd=parent) == row['target'],'archive symlink binding changed: '+row['path'])
            archive.addfile(info)
            require(checker.identity(os.stat(name,dir_fd=parent,follow_symlinks=False)) == checker.identity(before),'archive symlink changed: '+row['path'])
    finally:
        os.close(parent)


def expected_pax(info):
    result = {}
    name = info.name+'/' if info.isdir() and not info.name.endswith('/') else info.name
    for key,value in [('path',name),('linkpath',info.linkname)]:
        if not value.isascii() or len(value) > 100:
            result[key] = value
    if info.size >= 8**11:
        result['size'] = str(info.size)
    return result


def verify_archive(checker,descriptor,rows,engine_id):
    os.lseek(descriptor,0,os.SEEK_SET)
    with os.fdopen(os.dup(descriptor),'rb',buffering=0) as stream:
        with tarfile.open(fileobj=stream,mode='r|xz') as archive:
            for row in rows:
                actual = archive.next()
                expected = tar_info(checker,engine_id,row)
                require(actual is not None,'archive member missing')
                for key in ['name','type','mode','size','uid','gid','uname','gname','mtime','linkname','devmajor','devminor']:
                    require(getattr(actual,key) == getattr(expected,key),'archive header mismatch: '+expected.name+'/'+key)
                require(actual.pax_headers == expected_pax(expected),'archive unexpected or unnecessary PAX metadata: '+expected.name)
                if row['type'] == 'file':
                    source = archive.extractfile(actual)
                    require(source is not None,'archive file stream unavailable')
                    checksum = hashlib.sha256()
                    count = 0
                    while True:
                        data = source.read(CHUNK)
                        if not data:
                            break
                        checksum.update(data)
                        count += len(data)
                    require(count == row['bytes'] and checksum.hexdigest() == row['sha256'],'archive file readback mismatch: '+expected.name)
            require(archive.next() is None,'archive contains extra members')
    os.lseek(descriptor,0,os.SEEK_SET)
    checksum = hashlib.sha256()
    count = 0
    while True:
        data = os.read(descriptor,CHUNK)
        if not data:
            break
        checksum.update(data)
        count += len(data)
    return {'members':len(rows),'bytes':count,'sha256':checksum.hexdigest(),'streamedReadback':True,'extractedToDisk':False}


def safe_output(checker,value,lock_path,lock):
    output = checker.absolute(value)
    require(output.name.endswith('.tar.xz'),'output must end in .tar.xz')
    partial = output.with_name(output.name+'.partial')
    protected = [lock_path,CHECKER_PATH]+[checker.absolute(row['path']) for kind in ['evidence','producers'] for row in lock[kind]]
    for path in (output,partial):
        require(all(str(path).casefold() != str(other).casefold() for other in protected),'output overlaps a lock/reference/producer')
        for root in lock['roots']:
            declared = checker.absolute(root['path'])
            require(path != declared and declared not in path.parents,'output lies inside an input root')
    directory = checker.open_directory(output.parent)
    try:
        require(named_identity(directory,output.name) is None and named_identity(directory,partial.name) is None,'output or partial already exists')
        return output,partial,directory
    except BaseException:
        os.close(directory)
        raise


def publish(directory,partial,output,descriptor):
    linked = False
    try:
        require(owned(directory,partial,descriptor),'partial no longer names written inode')
        os.link(partial,output,src_dir_fd=directory,dst_dir_fd=directory,follow_symlinks=False)
        linked = True
        require(owned(directory,partial,descriptor) and owned(directory,output,descriptor),'publication inode differs')
        os.unlink(partial,dir_fd=directory)
        require(named_identity(directory,partial) is None and owned(directory,output,descriptor),'published output identity differs')
        os.fsync(directory)
        require(owned(directory,output,descriptor),'published output inode differs after fsync')
        remaining = free_bytes(directory)
        require(remaining >= RESERVE,'20GiB output filesystem reserve reached after publication')
        return remaining
    except BaseException:
        if linked and owned(directory,output,descriptor):
            if named_identity(directory,partial) is None:
                os.link(output,partial,src_dir_fd=directory,dst_dir_fd=directory,follow_symlinks=False)
            if owned(directory,partial,descriptor) and owned(directory,output,descriptor):
                os.unlink(output,dir_fd=directory)
        raise


def create_archive(lock_path,output_value,result):
    checker = load_checker()
    lock_path = checker.absolute(str(lock_path))
    lock_file,data = checker.reference(lock_path,None,capture=True,limit=LOCK_LIMIT)
    lock = checker.parse_json(data)
    checked = checker.validate(lock)
    require(sum(len(root['members']) for root in lock['roots']) <= 100000,'archive total input member budget exceeded')
    engine = next(root for root in lock['roots'] if root['role'] == 'engine')
    rows = archive_rows(checker,engine,lock['engineID'])
    logical = sum(row.get('bytes',0) for row in rows)
    peak = 2*logical+MARGIN
    result.update(lockSHA256=lock_file['sha256'],checkerSHA256=CHECKER_SHA256,inputCheck=checked,engineID=lock['engineID'],default_eligible=False,evidenceBoundary='bound-files-only',sourceClosure='not-claimed',scope='Archive an existing locked engine root only; no assembly recipe or all-source rebuild',storage={'logicalBytes':logical,'peakEstimateBytes':peak,'reserveBytes':RESERVE,'requiredFreeBytes':peak+RESERVE},memory={'peakEstimateBytes':MEMORY_ESTIMATE,'lockByteLimit':LOCK_LIMIT,'readChunkBytes':CHUNK,'xzPreset':XZ_PRESET})
    output,partial,directory = safe_output(checker,output_value,lock_path,lock)
    descriptor = None
    engine_fd = None
    try:
        result['storage']['freeBeforeBytes'] = free_bytes(directory)
        require(result['storage']['freeBeforeBytes'] >= peak+RESERVE,'archive peak plus20GiB reserve unavailable')
        engine_fd = checker.open_directory(checker.absolute(engine['path']))
        descriptor = os.open(partial.name,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=directory)
        result.update(partial=str(partial),output=str(output),partialCreated=True)
        with os.fdopen(os.dup(descriptor),'wb',buffering=0) as stream:
            bounded = BudgetWriter(stream,directory,peak)
            with lzma.LZMAFile(bounded,'wb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=XZ_PRESET) as compressed:
                with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as archive:
                    for row in rows:
                        add_member(checker,archive,engine_fd,row,lock['engineID'])
        os.fsync(descriptor)
        written = os.fstat(descriptor)
        require(owned(directory,partial.name,descriptor),'partial inode changed before readback')
        checker.confirm_directory(checker.absolute(engine['path']),engine_fd)
        receipt = verify_archive(checker,descriptor,rows,lock['engineID'])
        require(checker.identity(os.fstat(descriptor)) == checker.identity(written) and receipt['bytes'] == written.st_size,'partial changed during readback')
        checker.validate(lock)
        current_lock,_ = checker.reference(lock_path,lock_file['sha256'])
        require(current_lock['sha256'] == lock_file['sha256'],'lock changed before publication')
        checker.confirm_directory(output.parent,directory)
        require(owned(directory,partial.name,descriptor),'partial inode changed before publication')
        free_before_publication = free_bytes(directory)
        require(free_before_publication >= RESERVE,'20GiB output filesystem reserve reached before publication')
        free_after = publish(directory,partial.name,output.name,descriptor)
        result.update(passed=True,archive=receipt,partialRetained=False,outputNamesWrittenInode=True,publication='exclusive hardlink then owned partial unlink',storage=dict(result['storage'],freeBeforePublicationBytes=free_before_publication,freeAfterBytes=free_after))
    finally:
        if descriptor is not None:
            if not result.get('passed'):
                result['partialRetained'] = owned(directory,partial.name,descriptor)
                result['outputNamesWrittenInode'] = owned(directory,output.name,descriptor)
            os.close(descriptor)
        if engine_fd is not None:
            os.close(engine_fd)
        os.close(directory)


class Parser(argparse.ArgumentParser):
    def error(self,message):
        raise ValueError(message)


def main(arguments=None):
    result = {'schema':'cider.r-v1-package-archive/v1','passed':False,'checkerSHA256':CHECKER_SHA256,'evidenceBoundary':'bound-files-only','sourceClosure':'not-claimed'}
    try:
        parser = Parser()
        parser.add_argument('--lock',required=True)
        parser.add_argument('--output',required=True)
        args = parser.parse_args(arguments)
        create_archive(Path(os.path.abspath(args.lock)),args.output,result)
    except Exception as error:
        result.update(passed=False,error={'type':type(error).__name__,'message':str(error),'errno':getattr(error,'errno',None),'filename':getattr(error,'filename',None)})
    print(json.dumps(result,sort_keys=True))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
