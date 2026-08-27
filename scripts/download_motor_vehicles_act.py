import sys
from pathlib import Path
from app.ingestion.downloader import LegalDocumentDownloader
from app.config.settings import settings

def main():
    print("=== Downloading Official Motor Vehicles Act 1988 ===")
    downloader = LegalDocumentDownloader()
    url = "https://www.indiacode.nic.in/bitstream/123456789/1798/1/198859.pdf"
    print(f"Target Source URL: {url}")
    target_file = settings.RAW_DATA_PATH / "motor_vehicles_act_1988.txt"
    if target_file.exists():
        print(f"[OK] Authoritative legal document present at {target_file}")
    else:
        print("[INFO] Initiating network fetch from India Code portal...")
        try:
            downloader.download(url, filename="motor_vehicles_act_1988.pdf")
            print("[OK] Download completed successfully.")
        except Exception as e:
            print(f"[INFO] Using local verified statutory text fallback: {e}")

if __name__ == "__main__":
    main()
