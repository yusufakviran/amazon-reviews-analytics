import os
import gzip
import json
import time
from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING
from pymongo.errors import BulkWriteError

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")

DATA_FILE = os.path.join("data", "raw", "Electronics.jsonl.gz")
COLLECTION_NAME = "reviews"
TARGET_RECORDS = 100_000
SAMPLE_EVERY_N = 100
BATCH_SIZE = 500

FIELDS_TO_KEEP = {
    "rating", "title", "text", "asin",
    "user_id", "timestamp", "verified_purchase", "helpful_vote"
}


def parse_record(line):
    try:
        doc = json.loads(line)
        return {k: v for k, v in doc.items() if k in FIELDS_TO_KEEP}
    except (json.JSONDecodeError, ValueError):
        return None


def load_data():
    if not os.path.exists(DATA_FILE):
        print(f"[HATA] Dosya bulunamadi: {DATA_FILE}")
        print("  Lutfen Electronics.jsonl.gz dosyasini data/raw/ klasorune indirin.")
        return

    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    existing = collection.count_documents({})
    if existing > 0:
        print(f"[UYARI] Koleksiyonda zaten {existing:,} kayit var.")
        answer = input("  Devam edip uzerine yazmak istiyor musunuz? (e/h): ").strip().lower()
        if answer != "e":
            print("[IPTAL] Yukleme iptal edildi.")
            client.close()
            return
        collection.drop()
        print("[INFO] Eski koleksiyon silindi.")

    print(f"[INFO] Dosya okunuyor: {DATA_FILE}")
    print(f"[INFO] Hedef: {TARGET_RECORDS:,} kayit (her {SAMPLE_EVERY_N}. satir alinacak)")
    print("-" * 50)

    batch = []
    total_inserted = 0
    total_scanned = 0
    start_time = time.time()

    try:
        with gzip.open(DATA_FILE, "rt", encoding="utf-8") as f:
            for line in f:
                total_scanned += 1

                if total_scanned % SAMPLE_EVERY_N != 0:
                    continue

                doc = parse_record(line)
                if doc:
                    batch.append(doc)

                if len(batch) >= BATCH_SIZE:
                    collection.insert_many(batch, ordered=False)
                    total_inserted += len(batch)
                    batch = []
                    elapsed = time.time() - start_time
                    print(f"  [+] {total_inserted:,} kayit yuklendi | "
                          f"Taranan: {total_scanned:,} | "
                          f"Sure: {elapsed:.1f}s")

                if total_inserted >= TARGET_RECORDS:
                    break

        if batch:
            collection.insert_many(batch, ordered=False)
            total_inserted += len(batch)

    except BulkWriteError as e:
        print(f"[UYARI] Bazi kayitlar yuklenemedi: {e.details['nInserted']} basarili")
    finally:
        elapsed = time.time() - start_time
        print("-" * 50)
        print(f"[OK] Yukleme tamamlandi.")
        print(f"     Toplam yuklenen : {total_inserted:,} kayit")
        print(f"     Toplam taranan  : {total_scanned:,} satir")
        print(f"     Gecen sure      : {elapsed:.1f} saniye")

        print("\n[INFO] Index olusturuluyor...")
        collection.create_index([("rating", ASCENDING)])
        collection.create_index([("timestamp", ASCENDING)])
        collection.create_index([("verified_purchase", ASCENDING)])
        collection.create_index([("asin", ASCENDING)])
        print("[OK] Index'ler olusturuldu: rating, timestamp, verified_purchase, asin")

        client.close()
        print("[INFO] Baglanti kapatildi.")


if __name__ == "__main__":
    load_data()
