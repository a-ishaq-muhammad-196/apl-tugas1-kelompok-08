"""Prototipe lokal alur pengumpulan file (BUKAN sistem KALAM UMI).
Format '.pdf/.docx' adalah DATA UJI, bukan ketentuan resmi."""
import os, sqlite3, uuid, hashlib, zipfile, io
from dataclasses import dataclass

MB = 1024 * 1024  # asumsi: 1 MB = 1.048.576 byte

@dataclass(frozen=True)
class SubmissionPolicy:
    allowed: tuple = (".pdf", ".docx")
    max_bytes: int = 2 * MB
    max_files: int = 20

# Chain of Responsibility
class ValidationRule:
    def __init__(self, nxt=None): self.nxt = nxt
    def check(self, files, p):
        err = self.test(files, p)
        return err or (self.nxt.check(files, p) if self.nxt else None)

class CountRule(ValidationRule):
    def test(self, f, p):
        if not 1 <= len(f) <= p.max_files: return "JUMLAH_FILE"

class SizeRule(ValidationRule):
    def test(self, f, p):
        if any(not 0 < len(d) <= p.max_bytes for _, d in f): return "UKURAN"

class ExtensionRule(ValidationRule):
    def test(self, f, p):
        if any(os.path.splitext(n)[1].lower() not in p.allowed for n, _ in f): return "EKSTENSI"

def _is_docx(d):
    try: return "word/document.xml" in zipfile.ZipFile(io.BytesIO(d)).namelist()
    except zipfile.BadZipFile: return False

class ContentTypeRule(ValidationRule):
    def test(self, f, p):
        for n, d in f:
            ok = d.startswith(b"%PDF-") if n.lower().endswith(".pdf") else _is_docx(d)
            if not ok: return "TIPE_KONTEN"

CHAIN = CountRule(SizeRule(ExtensionRule(ContentTypeRule())))

# Observer
class EventBus:
    def __init__(self): self.observers = []
    def subscribe(self, fn): self.observers.append(fn)
    def publish(self, evt):
        for fn in self.observers: fn(evt)

class FileStorage:
    def __init__(self, root): self.root = root; self.fail = False; os.makedirs(root, exist_ok=True)
    def save(self, data):
        key = uuid.uuid4().hex; tmp = os.path.join(self.root, key + ".tmp")
        with open(tmp, "wb") as h:
            h.write(data); h.flush(); os.fsync(h.fileno())
        if self.fail: os.remove(tmp); raise OSError("storage gagal (simulasi)")
        os.replace(tmp, os.path.join(self.root, key)); return key
    def delete(self, key): os.remove(os.path.join(self.root, key))

# Repository
class SubmissionRepository:
    def __init__(self, path):
        self.db = sqlite3.connect(path); self.fail = False
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS submission(id TEXT PRIMARY KEY, owner TEXT, task TEXT,
          idem TEXT, UNIQUE(owner, task, idem));
        CREATE TABLE IF NOT EXISTS file(sid TEXT, key TEXT, name TEXT, sha256 TEXT);
        CREATE TABLE IF NOT EXISTS outbox(sid TEXT, sent INTEGER DEFAULT 0);""")
    def find(self, owner, task, idem):
        r = self.db.execute("SELECT id FROM submission WHERE owner=? AND task=? AND idem=?",
                            (owner, task, idem)).fetchone()
        return r and r[0]
    def save(self, sid, owner, task, idem, files):
        with self.db:  # satu transaksi: metadata + outbox
            self.db.execute("INSERT INTO submission VALUES(?,?,?,?)", (sid, owner, task, idem))
            if self.fail: raise sqlite3.OperationalError("database gagal (simulasi)")
            self.db.executemany("INSERT INTO file VALUES(?,?,?,?)", [(sid, *f) for f in files])
            self.db.execute("INSERT INTO outbox(sid) VALUES(?)", (sid,))
    def owner_of(self, sid):
        r = self.db.execute("SELECT owner FROM submission WHERE id=?", (sid,)).fetchone()
        return r and r[0]
    def count(self, t): return self.db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]

class SubmissionService:
    def __init__(self, repo, store, bus, policy): self.repo, self.store, self.bus, self.policy = repo, store, bus, policy
    def submit(self, owner, task, idem, files):
        old = self.repo.find(owner, task, idem)
        if old: return ("SUBMITTED", old)
        err = CHAIN.check(files, self.policy)
        if err: return ("REJECTED", err)
        saved, sid = [], uuid.uuid4().hex
        try:
            for n, d in files:
                saved.append((self.store.save(d), n, hashlib.sha256(d).hexdigest()))
            self.repo.save(sid, owner, task, idem, saved)
        except (OSError, sqlite3.Error):
            for k, _, _ in saved: self.store.delete(k)  # kompensasi
            return ("FAILED", None)
        try: self.bus.publish(sid)  # kegagalan observer tidak membatalkan pengumpulan
        except Exception: pass
        return ("SUBMITTED", sid)
    def can_read(self, user, role, sid):
        return role == "dosen_pengampu" or self.repo.owner_of(sid) == user
