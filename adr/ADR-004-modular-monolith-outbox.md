# ADR-004: Modular monolith berlapis dengan event melalui outbox

- Status: Diusulkan
- Tanggal pembaruan: 23 Desember 2026

## Konteks
Alur unggah perlu andal dan mudah diubah dalam sistem yang sudah berjalan.

## Alternatif
Konfigurasi saja; modular monolith; microservice

## Keputusan
Modul berlapis satu deployment, file privat, notifikasi asinkron via outbox.

## Konsekuensi
Operasi sederhana; berbagi sumber daya; event dapat ganda.

## Rujukan
Laporan Final Project BAB III dan BAB V.
