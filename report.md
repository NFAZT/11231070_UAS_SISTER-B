# Laporan Proyek UAS
## Sistem Terdistribusi dan Paralel B
### Pub-Sub Idempotent Log Aggregator
---

**Informasi Mahasiswa**

* **Nama** : Naufal Faza Adhitya
* **NIM** : 11231070
* **Mata Kuliah** : Sistem Terdistribusi dan Paralel B

**Tautan Penting**

* **Repository** :  [https://github.com/NFAZT/11231070_UAS_SISTER-B.git]
* **Link Video Demo** : [https://youtu.be/6qT3OAgnSuI]

---

## 1. Pendahuluan

Perkembangan sistem terdistribusi modern menuntut kemampuan untuk memproses data secara **paralel, toleran terhadap kegagalan, dan konsisten secara logis** meskipun berada dalam kondisi konkurensi tinggi. Salah satu permasalahan umum adalah **duplikasi event**, **reordering pesan**, serta **kegagalan parsial** pada worker atau jaringan.

Proyek UAS ini mengimplementasikan sebuah **Pub-Sub Log Aggregator** yang dirancang untuk:

- menerima event dalam jumlah besar,
- memproses event secara paralel,
- menjamin **idempotency** dan **exactly-once semantics secara logis**,
- tetap konsisten pada kondisi konkurensi tinggi,
- serta tahan terhadap restart dan kegagalan container.

Sistem dibangun mengikuti prinsip-prinsip dalam *Distributed Systems: Concepts and Design* (Coulouris et al., 2012), khususnya pada topik **Indirect Communication, Failure Handling, Transactions, dan Concurrency Control**.

---

## 2. Gambaran Umum Arsitektur Sistem

### 2.1 Model Arsitektur

Sistem menggunakan **arsitektur Publish–Subscribe** dengan pendekatan *microservices* yang dijalankan menggunakan **Docker Compose**.

Alur data secara umum:

1. **Publisher** mengirim event ke endpoint `/publish`
2. **Aggregator (FastAPI)**:
   - memvalidasi skema event
   - memasukkan event ke storage
   - melakukan deduplikasi berbasis `event_id`
3. **Worker background** memproses event secara paralel
4. **Database PostgreSQL** menyimpan data persisten
5. **Endpoint `/stats`** menyajikan metrik sistem

Arsitektur ini memisahkan:
- produsen data (publisher),
- pemroses data (aggregator + worker),
- dan penyimpanan data (PostgreSQL),

sehingga tercapai **loose coupling** dan **skalabilitas horizontal**.

---

## 3. Struktur File Proyek

Berikut adalah struktur direktori proyek **Pub-Sub Log Aggregator** beserta penjelasan peran masing-masing file. Struktur ini mencerminkan pemisahan tanggung jawab (*separation of concerns*) antara layanan, pengujian, dan infrastruktur.

UAS/
├── aggregator/
│   ├── **init**.py
│   ├── main.py
│   ├── models.py
│   ├── db.py
│   ├── worker.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── publisher/
│   ├── **init**.py
│   ├── main.py
│   ├── generator.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── db/
│   └── init.sql
│
├── docs/
│   └── schema.sql
│
├── k6/
│   └── publish.js
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_concurrent_publish_is_idempotent.py
│   ├── test_deduplicate_same_event.py
│   ├── test_event_fields_are_stripped_and_saved.py
│   ├── test_events_limit_parameter_is_respected.py
│   ├── test_get_events_filter_by_topic.py
│   ├── test_get_events_returns_saved_data.py
│   ├── test_health_check.py
│   ├── test_metrics_endpoint_returns_prometheus_block.py
│   ├── test_publish_batch_duplicate_items_are_counted_correctly.py
│   ├── test_publish_batch_events.py
│   ├── test_publish_rejects_empty_batch.py
│   ├── test_publish_single_event.py
│   ├── test_publisher_batch_generation_returns_requested_size.py
│   ├── test_publisher_generator_creates_duplicates.py
│   ├── test_recreate_database_keeps_data.py
│   ├── test_reject_extra_fields.py
│   ├── test_reject_invalid_payload.py
│   ├── test_same_event_id_different_topic.py
│   ├── test_stats_include_uptime_and_queue.py
│   └── test_stats_show_required_fields.py
│
├── docker-compose.yml
├── README.md
├── report.md
├── theory.md
├── .env.example
└── .gitignore

---

### 3.1 Direktori `aggregator/`

Merupakan inti sistem.

| File | Fungsi |
|---|---|
| `main.py` | Entry point FastAPI, routing endpoint |
| `models.py` | Validasi skema event (Pydantic) |
| `db.py` | Logika transaksi database dan upsert |
| `worker.py` | Background worker pemroses event |
| `Dockerfile` | Containerisasi layanan aggregator |

Aggregator bertanggung jawab atas:
- validasi data,
- kontrol transaksi,
- deduplikasi event,
- penghitungan statistik sistem.

---

### 3.2 Direktori `publisher/`

Berfungsi sebagai **event simulator**.

| File | Fungsi |
|---|---|
| `generator.py` | Generator event uji |
| `main.py` | Pengiriman event ke aggregator |
| `Dockerfile` | Container publisher |

Digunakan untuk:
- pengujian fungsional,
- simulasi event burst,
- integrasi dengan k6.

---

### 3.3 Database (`db/` dan `docs/`)

| File | Fungsi |
|---|---|
| `schema.sql` | Definisi tabel dan constraint |
| `init.sql` | Inisialisasi database |

Skema database menggunakan:
- **primary key & unique constraint pada `event_id`**
- **transaction-safe insert**
- **durable storage melalui Docker volume**

---

### 3.4 Pengujian Beban (`k6/`)

| File | Fungsi |
|---|---|
| `publish.js` | Load testing ≥ 20.000 event |

k6 digunakan untuk:
- menguji sistem pada kondisi **high concurrency**
- mensimulasikan duplikasi event masif
- memverifikasi konsistensi statistik

---

## 4. Keputusan Desain Sistem

### 4.1 Idempotency & Deduplication

Sistem mengimplementasikan pola **Idempotent Consumer**.

- Setiap event memiliki `event_id` unik
- Database menggunakan:
  ```sql
  INSERT ... ON CONFLICT (event_id) DO NOTHING

* Event duplikat **tidak memodifikasi state sistem**

Dengan pendekatan ini:

* sistem dapat menerima **at-least-once delivery**
* namun menghasilkan **exactly-once semantics secara logis**

Ini adalah solusi praktis terhadap keterbatasan sistem terdistribusi yang tidak dapat menjamin pengiriman tunggal tanpa koordinasi mahal.

---

### 4.2 Transaksi & Kontrol Konkurensi (Bab 8–9)

Setiap operasi penulisan event dibungkus dalam **transaksi database lokal** yang memenuhi sifat **ACID**:

* **Atomicity**: event + statistik ditulis bersama
* **Consistency**: constraint database dijaga
* **Isolation**: konkurensi worker tidak menyebabkan lost update
* **Durability**: data bertahan setelah crash

Alih-alih menggunakan locking eksplisit, sistem mengandalkan:

* **unique constraint**
* **atomic upsert**
* **optimistic concurrency**

Pendekatan ini terbukti lebih **scalable** dan **deadlock-free**.

---

### 4.3 Persistensi & Toleransi Kegagalan (Bab 6)

Sistem mendukung toleransi kegagalan melalui:

* **Docker Named Volume** untuk PostgreSQL
* kemampuan restart container tanpa kehilangan data
* retry mekanisme implicit pada Pub-Sub

Crash worker atau restart aggregator **tidak menyebabkan duplikasi data** karena deduplikasi dijamin di level storage.

---

## 5. Pengujian Unit & Integrasi (20 Skenario)

Sistem diuji menggunakan **pytest** dengan total **20 file pengujian**, mencakup hampir seluruh failure mode dan skenario konkurensi.

### 5.1 Ringkasan Cakupan Test

| Test                                                                          | Fokus Pengujian                                     |
| ------------------------------------------------------------------------------| ----------------------------------------------------|
| `test_concurrent_publish_is_idempotent.py`                                    | Idempotensi dan konkurensi publish paralel          |
| `test_deduplicate_same_event.py`                                              | Deduplikasi event dengan ID yang sama               |
| `test_event_fields_are_stripped_and_saved`                                    | Validasi dan normalisasi field event                |
| `test_events_limit_parameter_is_respected.py`                                 | Validasi parameter limit pada endpoint events       |
| `test_get_events_filter_by_topic.py`                                          | Filter event berdasarkan topic                      |
| `test_get_events_returns_saved_data.py`                                       | Pengambilan data event yang tersimpan               |
| `test_health_check.py`                                                        | Endpoint health check                               |
| `test_metrics_endpoint_returns_prometheus_block.py`                           | Endpoint metrics dan observability                  |
| `test_publish_batch_duplicate_items_are_counted_correctly.py`                 | Perhitungan duplikasi dalam batch                   |
| `test_publish_batch_events.py`                                                | Publish banyak event dalam satu batch               |
| `test_publish_rejects_empty_batch.py`                                         | Validasi batch kosong                               |
| `test_publish_single_event.py`                                                | Publish satu event                                  |
| `test_publisher_batch_generation_returns_requested_size.py`                   | Generasi batch sesuai ukuran yang diminta           |
| `test_publisher_generator_creates_duplicates.py`                              | Generasi event duplikat oleh publisher              |
| `test_recreate_database_keeps_data.py`                                        | Persistensi data setelah aplikasi dibuat ulang      |
| `test_reject_extra_fields.py`                                                 | Penolakan field yang tidak sesuai skema             |
| `test_reject_invalid_payload.py`                                              | Penanganan payload tidak valid                      |
| `test_same_event_id_different_topic.py`                                       | Event ID yang sama pada topic berbeda               |
| `test_stats_include_uptime_and_queue.py`                                      | Statistik uptime dan panjang antrean                |
| `test_stats_show_required_fields.py`                                          | Kelengkapan field pada endpoint statistik           |
| ------------------------------------------------------------------------------| ----------------------------------------------------|

**Semua pengujian berhasil dijalankan tanpa kegagalan.**

---

## 6. Analisis Performa & Load Testing (k6)

### 6.1 Hasil Uji Beban

Berdasarkan eksekusi terbaru:

| Metrik                 | Nilai  |
| ---------------------- | ------ |
| Total event diterima   | 22.800 |
| Event unik diproses    | 14.400 |
| Event duplikat dibuang | 8.400 |
| Failure rate           | 0.00%  |

### 6.2 Analisis

* Tingkat duplikasi ≈ **36.84%**
* Semua duplikasi berhasil ditangani
* Tidak terjadi lost update
* Melebihi batas minimum **20.000 event** sesuai rubrik

Ini membuktikan sistem mampu bekerja stabil pada kondisi **high concurrency**.

---

## 7. Keterkaitan dengan Teori Bab 1–13

| Bab       | Implementasi                            |
| --------- | --------------------------------------- |
| Bab 1     | Sistem terdistribusi tanpa global clock |
| Bab 2     | Arsitektur Pub-Sub                      |
| Bab 3     | At-least-once delivery                  |
| Bab 4–5   | Identitas event global                  |
| Bab 6     | Failure handling                        |
| Bab 7     | Eventual consistency                    |
| Bab 8     | Transaksi ACID                          |
| Bab 9     | Kontrol konkurensi                      |
| Bab 10–13 | Orkestrasi, keamanan, persistensi       |

---

## 8. Kesimpulan

Proyek ini berhasil mengimplementasikan **Pub-Sub Log Aggregator** yang:

* scalable,
* konsisten,
* tahan kegagalan,
* dan sesuai teori sistem terdistribusi.

Pendekatan **idempotent consumer + transactional upsert** terbukti efektif untuk menangani konkurensi tinggi tanpa koordinasi global.

---

## 9. Referensi (APA 7th)

Coulouris, G., Dollimore, J., Kindberg,  T., & Blair, G. (2012).
*Distributed systems: Concepts and design* (5th ed.). Addison-Wesley.

---

## 10. Cara Menjalankan Sistem

```bash
# Build & run
docker compose up --build -d

# Jalankan seluruh test
pytest tests/ -v

# Load testing
docker compose --profile load up --force-recreate

# Cek statistik
curl http://localhost:8080/stats
```

---