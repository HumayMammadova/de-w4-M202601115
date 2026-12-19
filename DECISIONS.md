# DECISIONS

## 1. Retry sayı və gecikmə

429 və 503 üçün maksimum 5 retry seçildi. Exponential backoff və jitter istifadə edildi. 429 cavabında Retry-After header-ə hörmət edilir.

**Rədd edilən alternativ:** sabit gecikmə. Səbəb: çoxlu client eyni anda yenidən sorğu göndərərək server yükünü artıra bilər.

## 2. İdempotentlik üsulu

Gold cədvəlində `(sensor, day)` primary key istifadə edildi və SQLite `ON CONFLICT DO UPDATE` ilə upsert edildi.

**Rədd edilən alternativ:** sadə INSERT. Səbəb: eyni gün ikinci dəfə işlədikdə duplicate sətrlər yarana bilər.

## 3. Partisiyalama

Bronze məlumatları `bronze/<tarix>/page_<n>.json` formasında tarix və səhifə üzrə saxlanılır.

**Rədd edilən alternativ:** bütün xam məlumatı bir faylda saxlamaq. Səbəb: gün və səhifə üzrə ayrıca idarə etmək daha əlverişlidir.
