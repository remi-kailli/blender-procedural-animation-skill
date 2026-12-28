"""Redo only the frames touched: each frame keeps the signature of what produced it.
For a trial or an isolated animation; a film goes through render_frames.py, which has its own record.

  C = FrameCache(folder, common=files_digest(rig, module) + settings)       # shared by every frame: files read, light, size, samples
  if C.todo('0012', data):          # pose, expression, camera of THIS frame; true if it is missing or if anything changed
      ...render folder/0012.png...
      C.done('0012', data)
A setting left out of `common` or `data` keeps an old frame without an error: put in everything the render reads.
python frame_cache.py : self-test."""
import hashlib, json, os


def files_digest(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(os.path.basename(p).encode())
        with open(p, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                h.update(b)
    return h.hexdigest()


class FrameCache:
    def __init__(self, folder, common='', ext='.png'):
        self.folder, self.ext, self.book = folder, ext, os.path.join(folder, 'images.json')
        self.common = common if isinstance(common, str) else json.dumps(common, sort_keys=True, default=repr)
        try:
            with open(self.book, encoding='utf-8') as f:
                self.seen = json.load(f)
        except (OSError, ValueError):
            self.seen = {}

    def sign(self, data):
        return hashlib.sha256((self.common + json.dumps(data, sort_keys=True, default=repr)).encode()).hexdigest()[:20]

    def todo(self, name, data):
        return self.seen.get(name) != self.sign(data) or not os.path.isfile(os.path.join(self.folder, name + self.ext))

    def done(self, name, data):
        os.makedirs(self.folder, exist_ok=True)
        self.seen[name] = self.sign(data)
        with open(self.book + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(self.seen, f)
        os.replace(self.book + '.tmp', self.book)

    def keep_only(self, names):
        """delete the surplus frames when the sequence became shorter"""
        for f in os.listdir(self.folder) if os.path.isdir(self.folder) else []:
            n, e = os.path.splitext(f)
            if e == self.ext and n not in names:
                os.unlink(os.path.join(self.folder, f))
                self.seen.pop(n, None)


if __name__ == '__main__':
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        a = FrameCache(d, 'v1')
        assert a.todo('1', (0, 1.5))
        open(os.path.join(d, '1.png'), 'w').close()
        a.done('1', (0, 1.5))
        assert not FrameCache(d, 'v1').todo('1', (0, 1.5)) and a.todo('1', (0, 1.6)) and FrameCache(d, 'v2').todo('1', (0, 1.5))
        os.unlink(os.path.join(d, '1.png'))
        assert a.todo('1', (0, 1.5))
        open(os.path.join(d, '2.png'), 'w').close()
        a.keep_only(['1'])
        assert not os.path.exists(os.path.join(d, '2.png'))
    print('self-test passed')
