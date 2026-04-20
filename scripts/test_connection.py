import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ConfigurationError

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")


def test_connection():
    if not MONGO_URI:
        print("[HATA] .env dosyasinda MONGO_URI bulunamadi.")
        return

    print(f"[INFO] Veritabani: {DB_NAME}")
    print("[INFO] MongoDB Atlas'a baglaniliyor...")

    client = None
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("[OK] Baglanti basarili -- Atlas cluster'a ulasildi.")

        db = client[DB_NAME]
        collections = db.list_collection_names()
        print(f"[OK] Veritabani: '{DB_NAME}' -- Mevcut koleksiyonlar: {collections or '(henuz bos)'}")

    except ConnectionFailure as e:
        print(f"[HATA] Baglanti kurulamadi: {e}")
    except ConfigurationError as e:
        print(f"[HATA] Yapilandirma hatasi: {e}")
    finally:
        if client:
            client.close()
            print("[INFO] Baglanti kapatildi.")


if __name__ == "__main__":
    test_connection()
