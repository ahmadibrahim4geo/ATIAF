"""Atomic new-raster writer for derived products; never replace an existing result."""
from contextlib import contextmanager
from pathlib import Path
import uuid
import os
import rasterio


def commit_new_file(temporary,path):
    """Reserve the final name atomically; never replace another writer's product."""
    temporary,path=Path(temporary),Path(path)
    fd=os.open(str(path),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    identity=os.fstat(fd);os.close(fd)
    try:
        current=path.stat()
        if (current.st_dev,current.st_ino,current.st_size)!=(identity.st_dev,identity.st_ino,0):
            raise FileExistsError('Output reservation changed: '+str(path))
        temporary.replace(path)
    except BaseException:
        if path.exists():
            current=path.stat()
            if (current.st_dev,current.st_ino,current.st_size)==(identity.st_dev,identity.st_ino,0): path.unlink()
        raise


@contextmanager
def atomic_raster(path, mode='w', **profile):
    path = Path(path)
    if mode != 'w' or path.exists():
        raise FileExistsError(f'Only new immutable raster writes are allowed: {path}')
    temporary = path.with_name('.tmp_' + uuid.uuid4().hex + '_' + path.name)
    try:
        with rasterio.open(temporary, 'w', **profile) as dataset:
            yield dataset
        with rasterio.open(temporary) as saved:
            saved.read(1, window=((0, 1), (0, 1)))
        if path.exists():
            raise FileExistsError(f'Preserving existing raster: {path}')
        commit_new_file(temporary,path)
    finally:
        if temporary.exists():
            temporary.unlink()  # Only this writer's private, generated partial file.
