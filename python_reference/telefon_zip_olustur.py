import os
import zipfile

# Klasör yolu
kaynak = r"c:\Users\ismai\Desktop\Projelerim\Geri Sayım Aracı"

# ZIP oluştur
print("📦 ZIP oluşturuluyor...")
with zipfile.ZipFile('GeriSayimAraci_Telefon.zip', 'w') as zipf:
    # Ana dosyalar
    zipf.write(os.path.join(kaynak, 'GeriSayim.py'), 'GeriSayimAraci/main.py')  # main.py olarak!
    zipf.write(os.path.join(kaynak, 'telegram_sync.py'), 'GeriSayimAraci/telegram_sync.py')
    
    # JSON dosyaları
    for file in os.listdir(kaynak):
        if file.endswith('.json'):
            zipf.write(os.path.join(kaynak, file), f'GeriSayimAraci/{file}')
    
    # Sesler klasörü
    sesler_path = os.path.join(kaynak, 'sesler')
    if os.path.exists(sesler_path):
        for root, dirs, files in os.walk(sesler_path):
            for file in files:
                if file.endswith(('.wav', '.mp3')):
                    dosya_yolu = os.path.join(root, file)
                    zipf.write(dosya_yolu, f'GeriSayimAraci/sesler/{file}')

print("✅ GeriSayimAraci_Telefon.zip hazır!")
print("\n📱 Şimdi ne yapmalısınız?")
print("1. ZIP dosyasını Telegram'dan kendinize gönderin")
print("2. Telefonda Telegram'dan indirin")
print("3. Dosya yöneticisi ile /sdcard/kivy/ içine çıkartın")
print("4. Kivy Launcher'ı açın ve 'GeriSayimAraci' seçin!")
print("\n🎉 HAZIR!")
