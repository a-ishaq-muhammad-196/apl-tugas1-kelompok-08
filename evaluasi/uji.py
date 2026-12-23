import io, os, tempfile, time, zipfile, platform, statistics
from prototipe import *

def docx():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z: z.writestr("word/document.xml", "<w/>")
    return b.getvalue()

def pdf(n): return b"%PDF-" + b"0" * (n - 5)

def new(policy=SubmissionPolicy()):
    d = tempfile.mkdtemp()
    bus = EventBus()
    s = SubmissionService(SubmissionRepository(d + "/db.sqlite"), FileStorage(d + "/files"), bus, policy)
    return s, bus

s, bus = new()
# QA-03a: file melanggar aturan
bad = {"ukuran 2 MB + 1 byte": [("a.pdf", pdf(2*MB+1))], "file kosong": [("a.pdf", b"")],
       "ekstensi .exe": [("a.exe", b"MZ00")], "PDF palsu": [("a.pdf", b"MZ0000")],
       "DOCX palsu": [("a.docx", b"PK00")], "21 file": [("a.pdf", pdf(10))]*21, "tanpa file": []}
rej = sum(s.submit("m1", "t1", f"bad{i}", f)[0] == "REJECTED" for i, f in enumerate(bad.values()))
print(f"UJI-01 ditolak: {rej}/{len(bad)}")
good = [[("a.pdf", pdf(2*MB))], [("b.docx", docx())], [("c.pdf", pdf(10))]*20]
acc = sum(s.submit("m1", "t1", f"ok{i}", f)[0] == "SUBMITTED" for i, f in enumerate(good))
print(f"UJI-02 diterima (termasuk tepat 2 MB dan 20 file): {acc}/{len(good)}")
# QA-03b: retry
s, bus = new()
ids = {s.submit("m1", "t1", "K1", [("a.pdf", pdf(1000))])[1] for _ in range(100)}
print(f"UJI-03 100 retry: catatan={s.repo.count('submission')}, id unik={len(ids)}")
# QA-03c: kegagalan parsial
for label, attr in (("storage", "store"), ("database", "repo")):
    s, bus = new(); getattr(s, attr).fail = True
    res = [s.submit("m1", "t1", f"k{i}", [("a.pdf", pdf(100))])[0] for i in range(50)]
    print(f"UJI-04 gagal {label}: FAILED={res.count('FAILED')}/50, metadata={s.repo.count('submission')}, "
          f"file yatim={len(os.listdir(s.store.root))}")
s, bus = new()
def boom(_): raise RuntimeError
bus.subscribe(boom)
print("UJI-05 notifikasi gagal ->", s.submit("m1", "t1", "n", [("a.pdf", pdf(100))])[0])
# QA-04
sid = s.submit("m1", "t1", "p", [("a.pdf", pdf(100))])[1]
denied = sum(not s.can_read(f"m{i}", "mahasiswa", sid) for i in range(2, 102))
print(f"UJI-06 akses mahasiswa lain ditolak: {denied}/100; pemilik={s.can_read('m1','mahasiswa',sid)}")
# QA-05
s, bus = new(SubmissionPolicy(max_bytes=5*MB))
print("UJI-07 batas 5 MB via konfigurasi, file 3 MB ->", s.submit("m1", "t1", "c", [("a.pdf", pdf(3*MB))])[0])
# QA-02 (fungsi validasi saja, tanpa jaringan)
f, p, t = [("a.pdf", pdf(2*MB))], SubmissionPolicy(), []
for _ in range(100):
    a = time.perf_counter(); CHAIN.check(f, p); t.append((time.perf_counter() - a) * 1000)
print(f"UJI-08 validasi 100x file 2 MB: P95={sorted(t)[94]:.3f} ms, median={statistics.median(t):.3f} ms")
print("Lingkungan:", platform.system(), platform.machine(), "Python", platform.python_version(), "CPU", os.cpu_count())
