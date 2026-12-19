# REPORT

## Tələbə

Tələbə ID: M202601115

## API kəşfi

Endpoint: `http://localhost:8000/v1/readings`

`per_page=20` ilə sorğular göndərildi. API-dən 200, 429 və 503 status kodları müşahidə edilir.

## Extract

Xam cavablar `bronze/<tarix>/page_<n>.json` formatında saxlanılır. 429 və 503 üçün retry, exponential backoff, jitter və Retry-After tətbiq olunur.

## Transform

Silver səviyyəsində məlumatlar Parquet formatına çevrilir. Gold səviyyəsində hər sensor və gün üçün orta temperatur, maksimum PM2.5 və PM2.5 > 35 olan saatların sayı hesablanır.

## Idempotent load

Gold məlumatları SQLite-a `(sensor, day)` açarı ilə upsert edilir.

Eyni məlumat iki dəfə yükləndikdə COUNT(*) 42 olaraq qaldı.

## Nəticələr

- Cəmi sorğu: 73
- 429: 7
- 503: 10
- Təkrar cəhd: 17
- Ən uzun gözləmə: 2.15 saniyə
- PM2.5 həddini ən çox aşan sensor: S28-4
- PM2.5 həddini ən çox aşan gün: 2026-11-03
- PM2.5 > 35 saat sayı: 10

## Airflow

DAG: `week4_M202601115`

Backfill: `2026-11-01` – `2026-11-07`

## Fərdi API nəticəsi

API şəhəri: Bakı

Sensor sayı: 6

Bir gün üçün `per_page=20` ilə 8 səhifə məlumat alındı.

## İdempotentlik sübutu

İlk yükləmədən əvvəl: 0 sətr

İlk yükləmədən sonra: 42 sətr

İkinci yükləmədən sonra: 42 sətr

Beləliklə ikinci yükləmədə sətr sayı dəyişmədi.
