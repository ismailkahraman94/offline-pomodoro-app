# 🍅 Flutter Pomodoro Timer - Kurulum Rehberi

## 🎯 Özellikler

✅ **Modern Arayüz:**
- Material Design 3
- Animasyonlu geçişler
- Dark/Light tema desteği
- Özelleştirilebilir renk temaları

✅ **Gelişmiş Zamanlayıcı:**
- Pomodoro / Kısa Mola / Uzun Mola
- Özelleştirilebilir süreler
- Otomatik mola başlatma seçeneği

✅ **İstatistikler ve Takip:**
- Günlük/Haftalık/Aylık grafikler
- Tamamlanan oturum geçmişi
- Odaklanma süreleri

✅ **Oyunlaştırma (Gamification):**
- XP ve Seviye sistemi
- Günlük görevler (Quests)
- Başarımlar (Achievements)
- Streak (Seri) takibi

✅ **Tamamen Offline:**
- İnternet gerektirmez
- Tüm veriler cihazda güvenle saklanır
- CSV dışa aktarma ve Yedekleme/Geri Yükleme

---

## ⚡ Kurulum ve Çalıştırma

### 1️⃣ Gereksinimler
- Flutter SDK yüklü olmalı
- VS Code (Flutter eklentileri ile)

### 2️⃣ Paketleri Yükle

Terminali açın ve şu komutu çalıştırın:

```powershell
flutter pub get
```

### 3️⃣ Uygulamayı Başlat (Windows)

```powershell
flutter run -d windows
```

### 4️⃣ Android APK Oluştur

Mobil cihazınızda kullanmak için APK oluşturabilirsiniz:

```powershell
flutter build apk --release
```

APK dosyası şurada oluşacaktır:
`build\app\outputs\flutter-apk\app-release.apk`

---

## 📂 Proje Yapısı

- **lib/main.dart**: Uygulama başlangıç noktası
- **lib/screens/**: Uygulama ekranları (Timer, İstatistikler, Görevler, Ayarlar)
- **lib/models/**: Veri modelleri (UserStats, Session, Quest vb.)
- **lib/services/**: Veri yönetimi (DataManager - SharedPreferences)
- **lib/utils/**: Yardımcı araçlar ve temalar

---

## 💾 Veri Yedekleme

Ayarlar > Veri Yönetimi menüsünden:
1. **Backup Yap**: Tüm verilerinizi JSON formatında kopyalar.
2. **Geri Yükle**: Kopyaladığınız JSON verisini yapıştırarak verilerinizi geri yükleyebilirsiniz.
3. **CSV Export**: Çalışma geçmişinizi Excel/Google Sheets için dışa aktarabilirsiniz.
