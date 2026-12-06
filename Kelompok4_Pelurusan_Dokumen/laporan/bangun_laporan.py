"""Membangun laporan .docx: python laporan/bangun_laporan.py  ->  laporan/Laporan_Kelompok4_Pelurusan_Dokumen.docx

Dua lintasan: lintasan 1 mengumpulkan judul/keterangan gambar & tabel (untuk daftar isi sementara),
lintasan 2 menulis dokumen final. Field daftar isi diperbarui otomatis oleh Word saat dibuka
(atau: Ctrl+A lalu F9).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import aset_laporan                       # noqa: E402
import docx_helpers as dh                 # noqa: E402
import isi_laporan as il                  # noqa: E402

OUT = os.path.join(HERE, "Laporan_Kelompok4_Pelurusan_Dokumen.docx")


def susun(doc, cnt, front):
    dh.configure_section(doc.sections[0], "cover")
    il.cover(doc)

    dh.new_section(doc, "front", restart=True)
    il.kata_pengantar(doc)
    dh.page_break(doc)
    il.daftar(doc, "DAFTAR ISI", r'TOC \o "1-3" \h \z \u', front["toc"])
    dh.page_break(doc)
    il.daftar(doc, "DAFTAR GAMBAR", r'TOC \h \z \c "Gambar"', front["fig"])
    dh.page_break(doc)
    il.daftar(doc, "DAFTAR TABEL", r'TOC \h \z \c "Tabel"', front["tab"])

    first = True
    for fn in (il.bab1, il.bab2, il.bab3, il.bab4, il.bab5):
        dh.new_section(doc, "main", first_page_special=True, restart=first)
        first = False
        fn(doc, cnt)
    dh.new_section(doc, "main", first_page_special=True)
    il.pustaka(doc)
    dh.new_section(doc, "main", first_page_special=True)
    il.lampiran_a(doc)
    dh.new_section(doc, "main", first_page_special=True)
    il.lampiran_b(doc, cnt)


def main():
    aset_laporan.main()
    # lintasan 1
    il.HEADS.clear()
    d1, c1 = dh.new_document(), dh.Counter()
    susun(d1, c1, {"toc": ["-"], "fig": ["-"], "tab": ["-"]})
    toc = []
    for lvl, t in il.HEADS:
        t = t.replace("\n", " ")
        toc.append(("      " * (lvl - 1)) + t)
    front = {"toc": toc, "fig": c1.fig_list, "tab": c1.tab_list}
    # lintasan 2
    il.HEADS.clear()
    doc, cnt = dh.new_document(update_on_open=True), dh.Counter()
    susun(doc, cnt, front)
    doc.core_properties.title = il.JUDUL
    doc.core_properties.author = "Kelompok 4"
    doc.save(OUT)
    print("tersimpan:", OUT, f"| {len(toc)} judul, {len(front['fig'])} gambar, {len(front['tab'])} tabel")


if __name__ == "__main__":
    main()
