import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys


SCHEMA = 'cider.r-v1-package-input-lock/v1'
RESULT_SCHEMA = 'cider.r-v1-package-input-check/v1'
LOCK_LIMIT = 32 * 1024**2
LINK_LIMIT = 40


class InvalidLock(ValueError):
    pass


def require(value, message):
    if not value:
        raise InvalidLock(message)


def fields(value, expected, label):
    require(isinstance(value,dict) and set(value) == set(expected),label+': fields differ from schema')


def text(value, label):
    require(isinstance(value,str) and bool(value) and all(ord(char) >= 32 and ord(char) != 127 for char in value),label+': invalid text/control byte')
    return value


def digest(value, label):
    require(isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value) is not None,label+': exact lowercase SHA256 required')


def mode(value, label):
    require(isinstance(value,str) and re.fullmatch('0[0-7]{3,4}',value) is not None,label+': octal mode required')
    return int(value,8)


def relative(value):
    text(value,'member path')
    path = PurePosixPath(value)
    require('\\' not in value and bool(path.parts) and not path.is_absolute() and path.as_posix() == value and all(part not in ('.','..') for part in path.parts),'member path must be canonical and relative')
    return value


def absolute(value):
    text(value,'absolute path')
    path = Path(value)
    require(path.is_absolute() and path.anchor == '/' and str(path) == value and len(path.parts) > 1 and all(part not in ('.','..') for part in path.parts),'absolute path must be canonical with a single / anchor')
    return path


def unique_object(pairs):
    result = {}
    for key,value in pairs:
        require(key not in result,'duplicate JSON object key: '+key)
        result[key] = value
    return result


def parse_json(data):
    def invalid_constant(value):
        raise InvalidLock('nonfinite JSON value: '+value)
    return json.loads(data.decode('utf-8'),object_pairs_hook=unique_object,parse_constant=invalid_constant)


def identity(value):
    return (value.st_dev,value.st_ino,value.st_mode,value.st_size,value.st_mtime_ns,value.st_ctime_ns)


def open_directory(path):
    descriptor = os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        for part in path.parts[1:]:
            require(part in os.listdir(descriptor),'directory path is missing or has a case alias: '+str(path))
            child = os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def read_file(directory, name, expected=None, capture=False, limit=None):
    before = os.stat(name,dir_fd=directory,follow_symlinks=False)
    require(stat.S_ISREG(before.st_mode),'ordinary file required: '+name)
    descriptor = os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=directory)
    try:
        opened = os.fstat(descriptor)
        require(identity(opened) == identity(before),'file changed before read: '+name)
        require(limit is None or opened.st_size <= limit,'file byte limit exceeded: '+name)
        checksum = hashlib.sha256()
        chunks = []
        count = 0
        while True:
            chunk = os.read(descriptor,1024*1024)
            if not chunk:
                break
            count += len(chunk)
            require(limit is None or count <= limit,'file byte limit exceeded: '+name)
            checksum.update(chunk)
            if capture:
                chunks.append(chunk)
        require(identity(os.fstat(descriptor)) == identity(opened) and identity(os.stat(name,dir_fd=directory,follow_symlinks=False)) == identity(opened) and count == opened.st_size,'file changed during read: '+name)
        actual = {'bytes':count,'mode':stat.S_IMODE(opened.st_mode),'sha256':checksum.hexdigest()}
        if expected is not None:
            require(actual['bytes'] == expected['bytes'] and actual['mode'] == mode(expected['mode'],name) and actual['sha256'] == expected['sha256'],'file binding mismatch: '+name)
        return actual,b''.join(chunks) if capture else None
    finally:
        os.close(descriptor)


def reference(path, expected_sha256, capture=False, limit=None):
    directory = open_directory(path.parent)
    try:
        require(path.name in os.listdir(directory),'reference path is missing or has a case alias: '+str(path))
        value,data = read_file(directory,path.name,capture=capture,limit=limit)
        confirm_directory(path.parent,directory)
        if expected_sha256 is not None:
            require(value['sha256'] == expected_sha256,'reference SHA256 mismatch: '+str(path))
        return value,data
    finally:
        os.close(directory)


def confirm_directory(path,descriptor):
    current = open_directory(path)
    try:
        require(identity(os.fstat(current)) == identity(os.fstat(descriptor)),'directory pathname changed: '+str(path))
    finally:
        os.close(current)


def member_schema(rows):
    require(isinstance(rows,list) and len(rows) <= 200000,'members must be a bounded list')
    result = {}
    folded = set()
    for row in rows:
        require(isinstance(row,dict),'member must be an object')
        kind = row.get('type')
        expected = {'file':{'path','type','bytes','mode','sha256'},'directory':{'path','type','mode'},'symlink':{'path','type','target'}}
        require(isinstance(kind,str) and kind in expected,'unknown member type')
        fields(row,expected[kind],'member')
        name = relative(row['path'])
        require(name.casefold() not in folded,'duplicate/case-alias member: '+name)
        folded.add(name.casefold())
        if kind in ('file','directory'):
            mode(row['mode'],name)
        if kind == 'file':
            require(type(row['bytes']) is int and row['bytes'] >= 0,'file bytes must be a nonnegative integer')
            digest(row['sha256'],name)
        if kind == 'symlink':
            target = text(row['target'],'symlink target')
            require(not target.startswith('/') and '\\' not in target,'symlink target must be relative')
        result[name] = row
    return result


def resolve_link(name, members):
    pending = name.split('/')
    resolved = []
    expansions = 0
    while pending:
        part = pending.pop(0)
        if part in ('','.'): 
            continue
        if part == '..':
            require(bool(resolved),'symlink escapes declared root: '+name)
            resolved.pop()
            continue
        current = '/'.join(resolved+[part])
        require(current in members,'symlink target missing/case alias: '+name)
        row = members[current]
        if row['type'] == 'symlink':
            expansions += 1
            require(expansions <= LINK_LIMIT,'symlink resolution budget exceeded or cycle: '+name)
            pending = row['target'].split('/')+pending
        else:
            require(not pending or row['type'] == 'directory','symlink traverses a non-directory: '+name)
            resolved.append(part)
    return '/'.join(resolved) or '.'


def inspect_root(root):
    members = member_schema(root['members'])
    seen = set()
    folded = set()
    manifest_data = None
    def walk(directory, prefix):
        nonlocal manifest_data
        before = os.fstat(directory)
        names = sorted(os.listdir(directory))
        for name in names:
            relative_name = prefix+'/'+name if prefix else name
            require(relative_name.casefold() not in folded,'actual member has a case alias: '+relative_name)
            folded.add(relative_name.casefold())
            require(relative_name in members,'extra actual member: '+relative_name)
            row = members[relative_name]
            seen.add(relative_name)
            actual = os.stat(name,dir_fd=directory,follow_symlinks=False)
            if stat.S_ISREG(actual.st_mode):
                require(row['type'] == 'file','member type mismatch: '+relative_name)
                capture = root['role'] == 'engine' and relative_name == 'manifest.json'
                _,data = read_file(directory,name,row,capture,1024**2 if capture else None)
                if capture:
                    manifest_data = data
            elif stat.S_ISDIR(actual.st_mode):
                require(row['type'] == 'directory' and stat.S_IMODE(actual.st_mode) == mode(row['mode'],relative_name),'directory binding mismatch: '+relative_name)
                child = os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=directory)
                try:
                    require(identity(os.fstat(child)) == identity(actual),'directory changed before traversal: '+relative_name)
                    walk(child,relative_name)
                    require(identity(os.stat(name,dir_fd=directory,follow_symlinks=False)) == identity(actual),'directory changed after traversal: '+relative_name)
                finally:
                    os.close(child)
            elif stat.S_ISLNK(actual.st_mode):
                require(row['type'] == 'symlink' and os.readlink(name,dir_fd=directory) == row['target'],'symlink target mismatch: '+relative_name)
                require(identity(os.stat(name,dir_fd=directory,follow_symlinks=False)) == identity(actual),'symlink changed during inspection: '+relative_name)
            else:
                raise InvalidLock('special member refused: '+relative_name)
        require(sorted(os.listdir(directory)) == names and identity(os.fstat(directory)) == identity(before),'directory changed during inventory: '+prefix)
    path = absolute(root['path'])
    descriptor = open_directory(path)
    try:
        require(stat.S_IMODE(os.fstat(descriptor).st_mode) == mode(root['mode'],root['id']),'root mode mismatch: '+root['id'])
        walk(descriptor,'')
        confirm_directory(path,descriptor)
    finally:
        os.close(descriptor)
    require(seen == set(members),'missing actual members: '+','.join(sorted(set(members)-seen)[:8]))
    links = {name:resolve_link(name,members) for name,row in members.items() if row['type'] == 'symlink'}
    return {'id':root['id'],'role':root['role'],'members':len(seen),'files':sum(row['type'] == 'file' for row in members.values()),'symlinks':len(links)},manifest_data


def validate(value):
    fields(value,{'schema','engineID','default_eligible','evidenceBoundary','sourceClosure','roots','evidence','producers'},'lock')
    require(value['schema'] == SCHEMA,'unsupported lock schema')
    require(isinstance(value['engineID'],str) and re.fullmatch('cider-r-v1-[a-z0-9][a-z0-9._-]{0,127}',value['engineID']) is not None,'invalid R v1 engineID')
    require(value['default_eligible'] is False,'default_eligible must be JSON false')
    require(value['evidenceBoundary'] == 'bound-files-only' and value['sourceClosure'] == 'not-claimed','unsupported evidence/source boundary')
    roots = value['roots']
    require(isinstance(roots,list) and 1 <= len(roots) <= 64,'roots must be a nonempty bounded list')
    ids = set()
    paths = []
    for root in roots:
        fields(root,{'id','role','path','mode','members'},'root')
        identifier = text(root['id'],'root id')
        require(re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]{0,63}',identifier) is not None and identifier.casefold() not in ids,'duplicate/invalid root id')
        ids.add(identifier.casefold())
        require(root['role'] in ('engine','input'),'invalid root role')
        mode(root['mode'],identifier)
        path = absolute(root['path'])
        require(all(str(path).casefold() != str(other).casefold() and path not in other.parents and other not in path.parents for other in paths),'duplicate/case-alias/nested roots refused')
        paths.append(path)
        member_schema(root['members'])
    require(sum(root['role'] == 'engine' for root in roots) == 1,'exactly one engine root required')
    for kind in ('evidence','producers'):
        rows = value[kind]
        require(isinstance(rows,list) and 1 <= len(rows) <= 10000,kind+' must be a nonempty bounded list')
        paths = set()
        for row in rows:
            fields(row,{'path','sha256'},kind+' reference')
            path = absolute(row['path'])
            require(str(path).casefold() not in paths,'duplicate/case-alias '+kind+' reference')
            paths.add(str(path).casefold())
            digest(row['sha256'],kind+' reference')
    checked = []
    for root in roots:
        row,manifest_data = inspect_root(root)
        if root['role'] == 'engine':
            require(manifest_data is not None,'engine root must bind ordinary manifest.json')
            manifest = parse_json(manifest_data)
            require(isinstance(manifest,dict) and manifest.get('id') == value['engineID'] and manifest.get('default_eligible') is False,'engine manifest identity/default binding mismatch')
        checked.append(row)
    references = {}
    for kind in ('evidence','producers'):
        for row in value[kind]:
            reference(absolute(row['path']),row['sha256'])
        references[kind] = len(value[kind])
    return {'schema':RESULT_SCHEMA,'passed':True,'engineID':value['engineID'],'default_eligible':False,'evidenceBoundary':'bound-files-only','sourceClosure':'not-claimed','roots':checked,'references':references}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InvalidLock(message)


def main(arguments=None):
    try:
        parser = Parser()
        parser.add_argument('--lock',required=True)
        parser.add_argument('--check-only',action='store_true',required=True)
        args = parser.parse_args(arguments)
        lock = absolute(os.path.abspath(args.lock))
        actual,data = reference(lock,None,capture=True,limit=LOCK_LIMIT)
        result = validate(parse_json(data))
        result['lockSHA256'] = actual['sha256']
        print(json.dumps(result,sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({'schema':RESULT_SCHEMA,'passed':False,'evidenceBoundary':'bound-files-only','sourceClosure':'not-claimed','error':str(exc)},sort_keys=True))
        return 1


if __name__ == '__main__':
    sys.exit(main())
