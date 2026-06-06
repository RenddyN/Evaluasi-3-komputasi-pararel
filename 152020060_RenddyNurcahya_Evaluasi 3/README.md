# Parallel Pump-Valve Controller Simulation

## Identitas

Nama: Renddy Nurcahya  
NRP: 152020060  
Kelas: CC  

## Deskripsi Proyek

Parallel Pump-Valve Controller Simulation adalah mini project untuk mata kuliah Komputasi Paralel. Proyek ini dibuat untuk mensimulasikan sistem kontrol beberapa channel yang terdiri dari micro-pump dan solenoid valve.
Proyek ini membandingkan waktu eksekusi ketika channel diproses satu per satu dan ketika channel diproses secara paralel.

## Tujuan Proyek

Tujuan proyek ini adalah membandingkan waktu eksekusi antara metode sequential dan metode parallel dalam menjalankan simulasi kontrol beberapa channel pump-valve.

Setiap channel menjalankan proses:

1. membaca nilai sensor simulasi;
2. menentukan status pump berdasarkan nilai moisture dan pressure;
3. menentukan status solenoid valve;
4. mensimulasikan delay aktuasi;
5. menyimpan hasil kontrol ke log.

## Metode yang Dibandingkan

1. Sequential Control
2. Parallel Static Distribution
3. Parallel Dynamic Distribution

## Teknologi yang Digunakan

- Python
- Multiprocessing / ProcessPoolExecutor
- Matplotlib
- CSV

## Struktur Folder

```text
src/
docs/
results/
requirements.txt
README.md
.gitignore
```

## Cara Menjalankan Program

Install dependency terlebih dahulu:

```bash
pip install -r requirements.txt
```

Jalankan program dengan perintah berikut:

```bash
python src/main.py --channels 16 --cycles 8 --workers 4 --delay-ms 25
```

Keterangan parameter:

- `--channels 16` menentukan jumlah channel pump-valve yang disimulasikan.
- `--cycles 8` menentukan jumlah siklus kontrol pada setiap channel.
- `--workers 4` menentukan jumlah worker paralel.
- `--delay-ms 25` menentukan delay aktuasi pada setiap siklus.

## Hasil Pengujian

Pengujian dilakukan dengan parameter:

```text
Channels = 16
Cycles = 8
Workers = 4
Delay = 25 ms
```

Hasil pengujian:

| Method             | Events | Pump ON | Alarms | Time (s) | Speedup |
| ------------------ | -----: | ------: | -----: | -------: | ------: |
| Sequential Control |    128 |      59 |      0 | 3.262920 |    1.00 |
| Parallel Static    |    128 |      59 |      0 | 2.534128 |    1.29 |
| Parallel Dynamic   |    128 |      59 |      0 | 2.486046 |    1.31 |


## Analisis Hasil

Berdasarkan hasil pengujian, seluruh metode menghasilkan jumlah event, aktivasi pump, dan alarm yang sama, yaitu 128 event, 59 aktivasi pump, dan 0 alarm. Hal ini menunjukkan bahwa perbedaan metode eksekusi tidak mengubah hasil logic control.

Metode sequential membutuhkan waktu paling lama, yaitu 3.338130 detik, karena seluruh channel diproses satu per satu. Metode parallel static membutuhkan waktu 1.328094 detik, sedangkan parallel dynamic membutuhkan waktu 1.452118 detik.

Pada pengujian ini, parallel static menjadi metode tercepat dengan speedup 2.51 kali dibandingkan sequential. Parallel dynamic juga lebih cepat daripada sequential dengan speedup 2.30 kali. Hasil ini menunjukkan bahwa pembagian pekerjaan secara paralel dapat mengurangi waktu eksekusi pada simulasi kontrol pump-valve dengan beberapa channel independen.

## Kesimpulan

Proyek ini menunjukkan bahwa simulasi kontrol beberapa channel pump-valve dapat dipercepat menggunakan pendekatan parallel. Pendekatan ini sesuai untuk pekerjaan yang terdiri dari banyak channel independen dan memiliki proses kontrol yang serupa.
