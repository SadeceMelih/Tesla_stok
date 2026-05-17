import undetected_chromedriver as uc
import time
import requests
from datetime import datetime

BOT_TOKEN = ""
ALICILAR = ["", ""] # telegram id ve grup id

KONTROL_ARALIGI = 10 
REFERANSLI_LINK = "https://www.tesla.com/tr_TR/inventory/new/my"

BILDIRIM_SAYACI = 0 

def telegram_mesaj_at(mesaj):
    # donguyle listedeki idlere gonder
    for chat_id in ALICILAR:
        if not chat_id:
            continue
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            requests.post(url, json={"chat_id": chat_id, "text": mesaj}, timeout=5)
        except Exception as e:
            print(f"Telegram hatasi ({chat_id}): {e}")

def botu_baslat():
    options = uc.ChromeOptions()
    options.add_argument("--disable-backgrounding-occluded-windows")
    options.add_argument("--disable-renderer-backgrounding")
    # resimleri kapat, hizlandir
    options.add_argument("--blink-settings=imagesEnabled=false")
    
    print("Sistem baslatildi.")
    
    driver = uc.Chrome(options=options, version_main=147) 
    
    global BILDIRIM_SAYACI
    
    try:
        while True:
            su_an = datetime.now().strftime("%H:%M:%S")
            print(f"[{su_an}] Tarama yapiliyor...")
            
            driver.get("https://www.tesla.com/tr_TR/inventory/new/my")
            time.sleep(6) # sayfa yuklenme bekleme suresi
            
            html = driver.page_source.lower()
            
            # stok kontrol kriterleri
            stok_var_mi = "model y" in html and ("inventory-card" in html or "result-title" in html)

            if stok_var_mi:
                if BILDIRIM_SAYACI < 2:
                    mesaj_metni = f"Model Y stokta var.\nSaat: {su_an}\nLink: {REFERANSLI_LINK}"
                    print(f"[{su_an}] Stok algilandi, bildirim gonderiliyor.")
                    telegram_mesaj_at(mesaj_metni)
                    BILDIRIM_SAYACI += 1
            else:
                if BILDIRIM_SAYACI > 0:
                    print(f"[{su_an}] Stok bitti, sayac sifirlandi.")
                BILDIRIM_SAYACI = 0

            time.sleep(KONTROL_ARALIGI)

    except Exception as e:
        print(f"Hata olustu: {e}")
        telegram_mesaj_at(f"Bot durdu. Hata: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    botu_baslat()