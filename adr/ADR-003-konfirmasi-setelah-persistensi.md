# ADR-003: Konfirmasi setelah file dan metadata tersimpan

- Status: Diterima sebagai keputusan rancangan (UTS)
- Tanggal pembaruan: 23 Desember 2026

## Konteks
Status sukses terlalu dini menyesatkan.

## Alternatif
BLOB di DB; file terpisah + kompensasi

## Keputusan
Sukses hanya setelah file tersimpan dan transaksi metadata commit; retry memakai Idempotency-Key.

## Konsekuensi
Status dapat dipercaya; perlu kompensasi dan rekonsiliasi.

## Rujukan
Laporan Final Project BAB III dan BAB V.
