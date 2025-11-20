import os
import json
import sys
from datetime import datetime, timedelta
import threading
import random

# Yeni sistemleri import et
try:
    from level_system import LevelSystem, XP_REWARDS
    from health_system import HealthReminders, BreakActivities
    from theme_system import ThemeManager
    from quest_system import QuestManager
    from analytics_system import ProductivityAnalyzer, BackupManager, CSVExporter
    from cycle_presets import CyclePresetManager
    from telegram_sync import TelegramCloudSync
except ImportError as e:
    print(f"Modül import hatası: {e}")
    # Fallback: Temel sınıfları oluştur
    class LevelSystem:
        def __init__(self, *args, **kwargs): pass
        def add_xp(self, *args, **kwargs): return False
        def get_level(self): return 1
        def get_xp(self): return 0
        def get_xp_percentage(self): return 0
        def get_title(self): return "Başlangıç"
    
    class HealthReminders:
        def __init__(self): pass
        def check_water_reminder(self): return False
        def check_eye_reminder(self): return False
        def get_water_message(self): return "Su için!"
        def get_eye_message(self): return "Göz dinlendir!"
    
    class BreakActivities:
        @staticmethod
        def get_random_activities(count=3): return []
    
    class ThemeManager:
        def __init__(self, *args, **kwargs): pass
        def get_theme_colors(self): return {}
        def toggle_theme(self): return "light"
    
    class QuestManager:
        def __init__(self, *args, **kwargs): pass
        def get_quests(self): return []
        def update_quest_progress(self, *args, **kwargs): return []
        def get_completion_percentage(self): return 0
    
    class ProductivityAnalyzer:
        def __init__(self, *args): pass
        def calculate_daily_score(self): return 0
        def get_most_productive_hours(self): return []
        def get_subject_statistics(self): return []
    
    class BackupManager:
        @staticmethod
        def create_backup(): return None, []
        @staticmethod
        def restore_backup(folder): return False
    
    class CSVExporter:
        @staticmethod
        def export_sessions(*args): return None
    
    class CyclePresetManager:
        def __init__(self, *args, **kwargs): pass
        def get_preset(self, pid): return {"cycle": [25,5,25,5,25,5,25,30]}
        def get_all_presets(self): return {}
    
    class TelegramCloudSync:
        def __init__(self, *args, **kwargs): pass
        def sync_upload(self): return False, "Modül yüklenmedi"
        def sync_download(self): return False, "Modül yüklenmedi"
        def start_auto_sync(self): return False, "Modül yüklenmedi"
        def stop_auto_sync(self): return False, "Modül yüklenmedi"
        def get_sync_status(self): return {"configured": False}
    
    XP_REWARDS = {}

# Kivy ses motoru ayarı - GStreamer kullan (MP3 desteği için)
os.environ['KIVY_AUDIO'] = 'sdl2,gstplayer,ffpyplayer'

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.uix.checkbox import CheckBox
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.audio import SoundLoader

# Grafik için matplotlib
import matplotlib
matplotlib.use('Agg')  # Backend ayarı (GUI olmadan)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from io import BytesIO

# SOUND_DIR ayarı: PyInstaller ile çalışabilmesi için düzeltildi
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SOUND_DIR = os.path.join(BASE_DIR, "sesler")

# Ses dosyası yükleme fonksiyonu - birden fazla format dener
def load_sound(sound_name):
    """Verilen ses dosyasını yükler. Önce .wav, sonra .ogg, en son .mp3 dener."""
    formats = ['.wav', '.ogg', '.mp3']
    for fmt in formats:
        sound_path = os.path.join(SOUND_DIR, sound_name + fmt)
        if os.path.exists(sound_path):
            sound = SoundLoader.load(sound_path)
            if sound:
                print(f"✓ Ses yüklendi: {sound_path}")
                return sound
            else:
                print(f"✗ Ses dosyası yüklenemedi (format desteklenmiyor): {sound_path}")
    print(f"✗ Hiçbir formatta ses dosyası bulunamadı: {sound_name}")
    return None

# Ses Yöneticisi - sesleri başlangıçta yükler ve saklar
class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.load_all_sounds()
    
    def load_all_sounds(self):
        """Tüm sesleri başlangıçta yükler"""
        # Timer sesleri
        sound_names = [
            "ilk", "son",  # Eski sesler (yedek)
            "basladi", "bitti",  # Türkçe timer sesleri
            "mola_basladi", "mola_bitti",  # Mola sesleri
            "tebrikler", "harika",  # Başarı mesajları
            # Geri sayım sesleri (0-10)
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"
        ]
        for name in sound_names:
            sound = load_sound(name)
            if sound:
                self.sounds[name] = sound
                print(f"✓ {name} sesi yüklendi")
    
    def play(self, sound_name, volume=1.0):
        """Ses çalar"""
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            # Eğer ses çalıyorsa durdur ve başa sar
            if sound.state == 'play':
                sound.stop()
            sound.volume = volume
            sound.play()
            print(f"♪ {sound_name} sesi çalınıyor (volume: {volume})")
            return True
        else:
            print(f"✗ Ses bulunamadı: {sound_name}")
            return False

# Global ses yöneticisi
sound_manager = SoundManager()

# ---------------- TELEGRAM NOTIFICATION ----------------
class TelegramNotifier:
    def __init__(self, config_file="telegram_config.json"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.config_file = os.path.join(app_dir, config_file)
        self.config = self.load_config()
        self.enabled = (self.config.get("enabled", False) and 
                       self.config.get("bot_token") and 
                       self.config.get("chat_id"))

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                pass
        return {"bot_token": "", "chat_id": "", "enabled": False}

    def send_message(self, message):
        """Telegram'a mesaj gönder (async)"""
        if not self.enabled:
            return
        
        def _send():
            try:
                import requests
                url = f"https://api.telegram.org/bot{self.config['bot_token']}/sendMessage"
                data = {
                    "chat_id": self.config['chat_id'],
                    "text": message,
                    "parse_mode": "HTML"
                }
                requests.post(url, data=data, timeout=5)
                print(f"✓ Telegram bildirimi gönderildi!")
            except Exception as e:
                print(f"✗ Telegram bildirimi gönderilemedi: {e}")
        
        # Arka planda gönder
        thread = threading.Thread(target=_send, daemon=True)
        thread.start()

# ---------------- STATISTICS MANAGER ----------------
class StatisticsManager:
    def __init__(self, filename="statistics.json"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.filename = os.path.join(app_dir, filename)
        self.stats = {
            "total_minutes": 0,
            "total_pomodoros": 0,
            "daily": {},  # "YYYY-MM-DD": {"minutes": 0, "pomodoros": 0}
            "sessions": [],  # [{"date": "...", "duration": ..., "type": "study/break", "note": "..."}]
            "daily_goal_minutes": 120,  # Varsayılan: 2 saat
            "daily_goal_pomodoros": 4   # Varsayılan: 4 Pomodoro
        }
        self.load_stats()

    def load_stats(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    self.stats = json.load(f)
            except Exception as e:
                print(f"İstatistikler yüklenirken hata: {e}")

    def save_stats(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.stats, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"İstatistikler kaydedilirken hata: {e}")

    def add_session(self, duration_minutes, session_type="study", note=""):
        """Bir çalışma oturumu ekle"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Günlük istatistikleri güncelle
        if today not in self.stats["daily"]:
            self.stats["daily"][today] = {"minutes": 0, "pomodoros": 0}
        
        self.stats["daily"][today]["minutes"] += duration_minutes
        
        if session_type == "study" and duration_minutes >= 20:  # 20+ dakika = 1 pomodoro
            self.stats["daily"][today]["pomodoros"] += 1
            self.stats["total_pomodoros"] += 1
        
        self.stats["total_minutes"] += duration_minutes
        
        # Oturum kaydı ekle
        self.stats["sessions"].append({
            "date": datetime.now().isoformat(),
            "duration": duration_minutes,
            "type": session_type,
            "note": note
        })
        
        self.save_stats()

    def get_today_stats(self):
        today = datetime.now().strftime("%Y-%m-%d")
        return self.stats["daily"].get(today, {"minutes": 0, "pomodoros": 0})

    def get_week_stats(self):
        """Son 7 günün istatistikleri"""
        total_minutes = 0
        total_pomodoros = 0
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            if date in self.stats["daily"]:
                total_minutes += self.stats["daily"][date]["minutes"]
                total_pomodoros += self.stats["daily"][date]["pomodoros"]
        return {"minutes": total_minutes, "pomodoros": total_pomodoros}

    def get_month_stats(self):
        """Son 30 günün istatistikleri"""
        total_minutes = 0
        total_pomodoros = 0
        for i in range(30):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            if date in self.stats["daily"]:
                total_minutes += self.stats["daily"][date]["minutes"]
                total_pomodoros += self.stats["daily"][date]["pomodoros"]
        return {"minutes": total_minutes, "pomodoros": total_pomodoros}

    def get_streak(self):
        """Arka arkaya çalışma serisi (streak)"""
        if not self.stats["daily"]:
            return 0
        
        streak = 0
        current_date = datetime.now().date()
        
        while True:
            date_str = current_date.strftime("%Y-%m-%d")
            if date_str in self.stats["daily"] and self.stats["daily"][date_str].get("minutes", 0) > 0:
                streak += 1
                current_date -= timedelta(days=1)
            else:
                break
        
        return streak

    def set_daily_goal(self, goal_type, value):
        """Günlük hedef belirle"""
        if goal_type == "minutes":
            self.stats["daily_goal_minutes"] = value
        elif goal_type == "pomodoros":
            self.stats["daily_goal_pomodoros"] = value
        self.save_stats()

    def get_daily_progress(self):
        """Bugünkü hedefe göre ilerleme yüzdesi"""
        today = self.get_today_stats()
        min_progress = min(100, (today["minutes"] / self.stats.get("daily_goal_minutes", 120)) * 100) if self.stats.get("daily_goal_minutes", 120) > 0 else 0
        pom_progress = min(100, (today["pomodoros"] / self.stats.get("daily_goal_pomodoros", 4)) * 100) if self.stats.get("daily_goal_pomodoros", 4) > 0 else 0
        return {"minutes": min_progress, "pomodoros": pom_progress}

    def get_weekly_data(self):
        """Son 7 günün günlük verilerini döndür (grafik için)"""
        data = []
        for i in range(6, -1, -1):  # 6 gün önce → bugün
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            day_name = (datetime.now() - timedelta(days=i)).strftime("%a")  # Pzt, Sal, ...
            stats = self.stats["daily"].get(date, {"minutes": 0, "pomodoros": 0})
            data.append({
                "date": date,
                "day": day_name,
                "minutes": stats["minutes"],
                "pomodoros": stats["pomodoros"]
            })
        return data

    def get_achievements(self):
        """Kazanılan rozetler"""
        achievements = []
        
        # Toplam istatistikler
        total_pom = self.stats.get("total_pomodoros", 0)
        total_min = self.stats.get("total_minutes", 0)
        total_hours = total_min // 60
        streak = self.get_streak()
        
        # Pomodoro Rozetleri
        if total_pom >= 1:
            achievements.append({"name": "İlk Adım", "icon": "🎯", "desc": "İlk Pomodoro'nu tamamladın!"})
        if total_pom >= 10:
            achievements.append({"name": "Başlangıç", "icon": "⭐", "desc": "10 Pomodoro tamamlandı"})
        if total_pom >= 50:
            achievements.append({"name": "Deneyimli", "icon": "🌟", "desc": "50 Pomodoro tamamlandı"})
        if total_pom >= 100:
            achievements.append({"name": "Uzman", "icon": "💎", "desc": "100 Pomodoro tamamlandı"})
        if total_pom >= 250:
            achievements.append({"name": "Master", "icon": "👑", "desc": "250 Pomodoro tamamlandı"})
        
        # Süre Rozetleri
        if total_hours >= 1:
            achievements.append({"name": "İlk Saat", "icon": "⏰", "desc": "1 saat çalıştın"})
        if total_hours >= 10:
            achievements.append({"name": "Kararlı", "icon": "💪", "desc": "10 saat çalıştın"})
        if total_hours >= 50:
            achievements.append({"name": "Azimli", "icon": "🔥", "desc": "50 saat çalıştın"})
        if total_hours >= 100:
            achievements.append({"name": "Efsane", "icon": "🏆", "desc": "100 saat çalıştın"})
        
        # Streak Rozetleri
        if streak >= 3:
            achievements.append({"name": "3 Günlük Seri", "icon": "🔥", "desc": f"{streak} gün üst üste çalışıyorsun"})
        if streak >= 7:
            achievements.append({"name": "Haftalık Şampiyon", "icon": "🏅", "desc": f"{streak} gün üst üste çalışıyorsun"})
        if streak >= 30:
            achievements.append({"name": "Aylık Kahraman", "icon": "🎖️", "desc": f"{streak} gün üst üste çalışıyorsun"})
        
        return achievements

# ---------------- SETTINGS YÖNETİMİ ----------------
class SettingsManager:
    def __init__(self, filename="settings.json"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.filename = os.path.join(app_dir, filename)
        self.defaults = {
            "font_size": 120,
            "dark_mode": False,
            "always_on_top": False,
            "sound_volume": 1.0,
            "enable_tick_sound": True,
            "auto_start_break": False,
            "notification_enabled": True
        }
        self.settings = {}
        self.load_settings()

    def load_settings(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    loaded_settings = json.load(f)
                    self.settings = {}
                    for key in self.defaults:
                        self.settings[key] = loaded_settings.get(key, self.defaults[key])
            except Exception as e:
                print(f"Ayarlar yüklenirken hata: {e}")
                self.settings = self.defaults.copy()
        else:
            self.settings = self.defaults.copy()
        self.save_settings()

    def save_settings(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Ayarlar kaydedilirken hata: {e}")

    def update_setting(self, key, value):
        self.settings[key] = value
        self.save_settings()
    
    def get_telegram_config(self):
        """Telegram bot config'i al"""
        try:
            # telegram_config.json dosyasını oku
            config_file = os.path.join(os.path.dirname(self.filename), "telegram_config.json")
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return {
                        "bot_token": config.get("BOT_TOKEN"),
                        "chat_id": config.get("CHAT_ID")
                    }
        except Exception as e:
            print(f"Telegram config okuma hatası: {e}")
        
        return {"bot_token": None, "chat_id": None}

# ---------------- GÖREV YÖNETİMİ ----------------
class TaskManager:
    def __init__(self, filename="tasks.json"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.filename = os.path.join(app_dir, filename)
        self.tasks = []
        self.load_tasks()

    def load_tasks(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except Exception as e:
                print(f"Görevler yüklenirken hata: {e}")

    def save_tasks(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Görevler kaydedilirken hata: {e}")

    def add_task(self, task_text):
        self.tasks.append({"text": task_text, "completed": False, "created": datetime.now().isoformat()})
        self.save_tasks()

    def remove_task(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks.pop(index)
            self.save_tasks()

    def toggle_task(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks[index]["completed"] = not self.tasks[index]["completed"]
            self.save_tasks()

# ---------------- TIMER BASE CLASS ----------------
class BaseTimer(BoxLayout):
    def __init__(self, settings_manager, stats_manager, telegram_notifier=None, level_system=None, quest_manager=None, **kwargs):
        super(BaseTimer, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.settings_manager = settings_manager
        self.stats_manager = stats_manager
        self.telegram_notifier = telegram_notifier
        self.level_system = level_system  # XP sistemi
        self.quest_manager = quest_manager  # Quest sistemi
        self.remaining_seconds = 0
        self.initial_seconds = 0
        self.timer_event = None
        self.paused = False
        self.session_type = "study"  # "study" veya "break"
        self.current_note = ""
        
        # Otomatik Pomodoro döngüsü
        self.auto_cycle_enabled = True  # Varsayılan olarak AÇIK
        self.cycle_count = 0  # Kaçıncı pomodoro (0-7)
        self.pomodoro_cycle = [25, 5, 25, 5, 25, 5, 25, 30]  # 25-5-25-5-25-5-25-30

    def play_sound(self, sound_name):
        """Ses çalar"""
        volume = self.settings_manager.settings.get("sound_volume", 1.0)
        sound_manager.play(sound_name, volume)

    def start_timer(self, minutes, session_type="study", note=""):
        if self.timer_event and self.paused:
            self.paused = False
            return

        self.initial_seconds = minutes * 60
        self.remaining_seconds = self.initial_seconds
        self.session_type = session_type
        self.current_note = note
        self.update_timer_display()

        # Türkçe ses: "Geri sayım başladı!" veya "Mola başladı, dinlenin!"
        if session_type == "study":
            self.play_sound("basladi")
        else:
            self.play_sound("mola_basladi")
        
        # Telegram bildirimi
        if self.telegram_notifier:
            emoji = "🎯" if session_type == "study" else "☕"
            msg = f"{emoji} <b>{minutes} dakikalık {('Çalışma' if session_type=='study' else 'Mola')}</b> başladı!"
            if note:
                msg += f"\nKonu: {note}"
            self.telegram_notifier.send_message(msg)

        if not self.timer_event:
            self.timer_event = Clock.schedule_interval(self.update, 1)

    def pause_timer(self):
        if self.timer_event:
            self.paused = not self.paused

    def reset_timer(self):
        if self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None
        self.remaining_seconds = 0
        self.update_timer_display()
        self.paused = False

    def update(self, dt):
        if not self.paused:
            if self.remaining_seconds > 0:
                self.remaining_seconds -= 1
                self.update_timer_display()
                
                # Son 10 saniyede Türkçe geri sayım
                if self.remaining_seconds <= 10 and self.remaining_seconds > 0:
                    # "10", "9", "8"... seslerini çal
                    self.play_sound(str(self.remaining_seconds))
                elif self.remaining_seconds == 0:
                    # "Sıfır!" sesi
                    self.play_sound("0")
            else:
                self.stop_timer()

    def update_timer_display(self):
        pass  # Alt sınıflar implement edecek

    def stop_timer(self):
        if self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None
        
        # İstatistiklere ekle
        duration_minutes = self.initial_seconds // 60
        self.stats_manager.add_session(duration_minutes, self.session_type, self.current_note)
        
        # Quest Güncellemeleri!
        if self.quest_manager:
            completed_quests = []
            if self.session_type == "study":
                # Pomodoro quest
                completed_quests.extend(self.quest_manager.update_quest_progress("pomodoros", 1))
                # Çalışma süresi quest
                completed_quests.extend(self.quest_manager.update_quest_progress("minutes", duration_minutes))
                # Odaklanma quest (pause olmadıysa)
                if not self.paused:
                    completed_quests.extend(self.quest_manager.update_quest_progress("focus", 1))
            
            # Tamamlanan questler için bonus XP
            for quest in completed_quests:
                if self.level_system:
                    self.level_system.add_xp(quest["xp_reward"], quest["title"])
        
        # XP Kazan!
        if self.level_system:
            xp_amount = 0
            xp_reason = ""
            if self.session_type == "study":
                xp_amount = XP_REWARDS.get("pomodoro_complete", 10)
                xp_reason = "Pomodoro tamamlandı"
            else:
                xp_amount = XP_REWARDS.get("break_complete", 5)
                xp_reason = "Mola tamamlandı"
            
            leveled_up = self.level_system.add_xp(xp_amount, xp_reason)
            print(f"⭐ +{xp_amount} XP kazandın! ({xp_reason})")
            
            # Level atladıysa özel ses ve bildirim
            if leveled_up:
                self.play_sound("harika")  # Level up sesi
                print(f"🎉 LEVEL UP! Seviye {self.level_system.get_level()} - {self.level_system.get_title()}")
        
        self.update_timer_display()
        
        # Türkçe ses: "Süre doldu!" veya "Mola bitti, çalışmaya devam!"
        if self.session_type == "study":
            # %50 şansla "Tebrikler!" veya "Süre doldu!" 
            if random.random() < 0.5:
                self.play_sound("tebrikler")
            else:
                self.play_sound("bitti")
        else:
            self.play_sound("mola_bitti")

        # Telegram bildirimi
        if self.telegram_notifier:
            emoji = "✅" if self.session_type == "study" else "☕"
            streak = self.stats_manager.get_streak()
            today = self.stats_manager.get_today_stats()
            
            msg = f"{emoji} <b>Süre Doldu!</b>\n\n"
            msg += f"📝 {duration_minutes} dakikalık {('çalışma' if self.session_type=='study' else 'mola')} tamamlandı!\n"
            msg += f"📊 Bugün: {today['minutes']} dk | {today['pomodoros']} Pomodoro\n"
            if streak > 0:
                msg += f"🔥 Seri: {streak} gün\n"
            
            # XP bilgisi ekle
            if self.level_system:
                msg += f"⭐ Level {self.level_system.get_level()} - {self.level_system.get_title()}"
            
            self.telegram_notifier.send_message(msg)

        # Windows bildirimi
        if self.settings_manager.settings.get("notification_enabled", True):
            try:
                from plyer import notification
                notification.notify(
                    title="Süre Doldu!",
                    message=f"{duration_minutes} dakikalık {self.session_type} tamamlandı!",
                    timeout=10
                )
            except:
                pass  # plyer yüklü değilse sessizce geç
        
        # Otomatik Pomodoro döngüsü
        if self.auto_cycle_enabled and hasattr(self, 'pomodoro_cycle'):
            self.cycle_count += 1
            if self.cycle_count >= len(self.pomodoro_cycle):
                self.cycle_count = 0  # Döngüyü yeniden başlat
                print("🔄 Pomodoro döngüsü tamamlandı! Yeniden başlatılıyor...")
            
            # Sonraki süreyi başlat
            next_duration = self.pomodoro_cycle[self.cycle_count]
            next_type = "study" if self.cycle_count % 2 == 0 else "break"
            
            print(f"🔄 Otomatik başlatılıyor: {next_duration} dk {next_type}")
            
            # 3 saniye sonra otomatik başlat
            Clock.schedule_once(lambda dt: self.start_timer(next_duration, next_type, f"Otomatik {next_type}"), 3)

        # Popup
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        msg = f"{'Çalışma' if self.session_type == 'study' else 'Mola'} süresi doldu!\n"
        msg += f"Toplam: {duration_minutes} dakika"
        content.add_widget(Label(text=msg))
        close_button = Button(text="Tamam", size_hint=(1, 0.3))
        content.add_widget(close_button)
        popup = Popup(title="Süre Doldu!", content=content, size_hint=(0.6, 0.4))
        close_button.bind(on_press=popup.dismiss)
        popup.open()

# ---------------- BİRLEŞİK TİMER SEKMESİ (ÇALIŞMA + MOLA) ----------------
class UnifiedTimerTab(BaseTimer):
    def __init__(self, settings_manager, stats_manager, telegram_notifier=None, level_system=None, health_reminders=None, quest_manager=None, **kwargs):
        super(UnifiedTimerTab, self).__init__(settings_manager, stats_manager, telegram_notifier, level_system, quest_manager, **kwargs)
        
        self.health_reminders = health_reminders
        
        # En Üst: Level & XP Göstergesi
        if level_system:
            level_box = BoxLayout(orientation="horizontal", size_hint=(1, 0.06), spacing=5, padding=5)
            self.level_label = Label(
                text=f"🎮 Level {level_system.get_level()} - {level_system.get_title()}", 
                font_size=14, 
                size_hint=(0.5, 1)
            )
            self.xp_progress = ProgressBar(max=100, value=level_system.get_xp_percentage(), size_hint=(0.4, 1))
            self.xp_label = Label(
                text=f"{level_system.get_xp()}/{level_system.get_xp_for_next_level(level_system.get_level())} XP",
                font_size=12,
                size_hint=(0.1, 1)
            )
            level_box.add_widget(self.level_label)
            level_box.add_widget(self.xp_progress)
            level_box.add_widget(self.xp_label)
            self.add_widget(level_box)
        
        # Üst kısım: Streak ve İstatistikler
        stats_box = BoxLayout(orientation="horizontal", size_hint=(1, 0.07), spacing=5, padding=5)
        self.streak_label = Label(text="🔥 0 gün seri", font_size=14, size_hint=(0.25, 1))
        self.stats_label = Label(text="📊 Bugün: 0 dk | 0 Pomodoro", font_size=14, size_hint=(0.5, 1))
        self.clock_label = Label(text="🕐 00:00:00", font_size=14, size_hint=(0.25, 1))
        stats_box.add_widget(self.streak_label)
        stats_box.add_widget(self.stats_label)
        stats_box.add_widget(self.clock_label)
        self.add_widget(stats_box)
        
        # Saat güncelleme başlat
        Clock.schedule_interval(self.update_clock, 1)
        
        # Progress bar (hedef göstergesi)
        progress_box = BoxLayout(orientation="vertical", size_hint=(1, 0.08), spacing=2, padding=5)
        self.goal_label = Label(text="Hedef: 0/4 Pomodoro", font_size=14, size_hint=(1, 0.4))
        self.progress_bar = ProgressBar(max=100, value=0, size_hint=(1, 0.6))
        progress_box.add_widget(self.goal_label)
        progress_box.add_widget(self.progress_bar)
        self.add_widget(progress_box)
        
        # Timer label (büyük sayaç)
        self.timer_label = Label(
            text="00:00", 
            font_size=self.settings_manager.settings.get("font_size", 120),
            size_hint=(1, 0.3)
        )
        self.add_widget(self.timer_label)
        
        # Mod seçimi (Çalışma / Mola)
        mode_box = BoxLayout(orientation="horizontal", size_hint=(1, 0.08), spacing=10, padding=5)
        mode_box.add_widget(Label(text="Mod:", font_size=18, size_hint=(0.2, 1)))
        self.mode_study_btn = Button(text="🎯 Çalışma", font_size=18, background_color=(0.2, 0.8, 0.2, 1))
        self.mode_break_btn = Button(text="☕ Mola", font_size=18, background_color=(0.5, 0.5, 0.5, 1))
        self.mode_study_btn.bind(on_press=self.select_study_mode)
        self.mode_break_btn.bind(on_press=self.select_break_mode)
        mode_box.add_widget(self.mode_study_btn)
        mode_box.add_widget(self.mode_break_btn)
        self.add_widget(mode_box)
        self.current_mode = "study"  # Varsayılan mod
        
        # Not girişi
        note_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.08), spacing=5, padding=5)
        note_layout.add_widget(Label(text="Konu:", font_size=16, size_hint=(0.2, 1)))
        self.note_input = TextInput(hint_text="Ne üzerinde çalışacaksın?", multiline=False, size_hint=(0.8, 1))
        note_layout.add_widget(self.note_input)
        self.add_widget(note_layout)
        
        # Süre seçimi
        input_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.12), spacing=5, padding=5)
        input_layout.add_widget(Label(text="Süre (dk):", font_size=16, size_hint=(0.2, 1)))
        self.time_input = TextInput(
            text="25",
            multiline=False,
            input_filter="int",
            font_size=20,
            size_hint=(0.15, 1)
        )
        input_layout.add_widget(self.time_input)
        
        # Hızlı süre butonları
        for duration in [5, 10, 15, 20, 25, 30, 45, 60]:
            btn = Button(text=str(duration), font_size=16)
            btn.bind(on_press=lambda instance, d=duration: self.set_quick_time(d))
            input_layout.add_widget(btn)
        self.add_widget(input_layout)
        
        # Kontrol butonları
        control_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.14), spacing=10, padding=5)
        self.start_button = Button(text="🎯 Başlat", font_size=20, background_color=(0.2, 0.8, 0.2, 1))
        self.pause_button = Button(text="⏸ Duraklat", font_size=20)
        self.reset_button = Button(text="🔄 Sıfırla", font_size=20)
        self.auto_cycle_button = Button(text="🔄 Oto Döngü: ON", font_size=16, background_color=(0.2, 0.8, 0.2, 1))
        control_layout.add_widget(self.start_button)
        control_layout.add_widget(self.pause_button)
        control_layout.add_widget(self.reset_button)
        control_layout.add_widget(self.auto_cycle_button)
        self.add_widget(control_layout)
        
        self.start_button.bind(on_press=self.on_start)
        self.pause_button.bind(on_press=lambda x: self.pause_timer())
        self.reset_button.bind(on_press=lambda x: self.reset_timer())
        self.auto_cycle_button.bind(on_press=self.toggle_auto_cycle)
        
        # İlk güncelleme
        self.update_timer_display()
        self.update_stats_display()
    
    def select_study_mode(self, instance):
        """Çalışma modunu seç"""
        self.current_mode = "study"
        self.mode_study_btn.background_color = (0.2, 0.8, 0.2, 1)
        self.mode_break_btn.background_color = (0.5, 0.5, 0.5, 1)
        self.time_input.text = "25"
        print("✓ Çalışma modu seçildi")
    
    def select_break_mode(self, instance):
        """Mola modunu seç"""
        self.current_mode = "break"
        self.mode_break_btn.background_color = (0.8, 0.6, 0.2, 1)
        self.mode_study_btn.background_color = (0.5, 0.5, 0.5, 1)
        self.time_input.text = "5"
        print("✓ Mola modu seçildi")
    
    def set_quick_time(self, minutes):
        self.time_input.text = str(minutes)
    
    def on_start(self, instance):
        try:
            minutes = int(self.time_input.text)
            if minutes > 0:
                note = self.note_input.text.strip() or f"{minutes} dakika {self.current_mode}"
                self.start_timer(minutes, self.current_mode, note)
                self.update_stats_display()
        except ValueError:
            pass
    
    def update_timer_display(self):
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        self.timer_label.text = f"{minutes:02d}:{seconds:02d}"
        self.timer_label.font_size = self.settings_manager.settings.get("font_size", 120)
    
    def update_clock(self, dt):
        """Gerçek dünya saatini güncelle"""
        from datetime import datetime
        now = datetime.now()
        self.clock_label.text = f"🕐 {now.strftime('%H:%M:%S')}"
    
    def update_stats_display(self):
        today = self.stats_manager.get_today_stats()
        self.stats_label.text = f"📊 Bugün: {today['minutes']} dk | {today['pomodoros']} Pomodoro"
        
        # Streak güncelle
        streak = self.stats_manager.get_streak()
        streak_text = f"🔥 {streak} gün seri" if streak > 0 else "📅 Bugün başla!"
        self.streak_label.text = streak_text
        
        # Progress bar güncelle
        progress_data = self.stats_manager.get_daily_progress()
        self.progress_bar.value = progress_data["pomodoros"]
        
        # Hedef label güncelle
        goal = self.stats_manager.stats.get("daily_goal_pomodoros", 4)
        self.goal_label.text = f"Hedef: {today['pomodoros']}/{goal} Pomodoro (%{progress_data['pomodoros']:.0f})"
        
        # Level göstergesini güncelle
        if self.level_system and hasattr(self, 'level_label'):
            self.level_label.text = f"🎮 Level {self.level_system.get_level()} - {self.level_system.get_title()}"
            self.xp_progress.value = self.level_system.get_xp_percentage()
            self.xp_label.text = f"{self.level_system.get_xp()}/{self.level_system.get_xp_for_next_level(self.level_system.get_level())} XP"
    
    def toggle_auto_cycle(self, instance):
        """Otomatik Pomodoro döngüsünü aç/kapat"""
        self.auto_cycle_enabled = not self.auto_cycle_enabled
        if self.auto_cycle_enabled:
            self.auto_cycle_button.text = "🔄 Oto Döngü: ON"
            self.auto_cycle_button.background_color = (0.2, 0.8, 0.2, 1)
            self.cycle_count = 0  # Döngüyü başa al
            print("✓ Otomatik Pomodoro döngüsü AÇIK (25-5-25-5-25-5-25-30)")
        else:
            self.auto_cycle_button.text = "🔄 Oto Döngü: OFF"
            self.auto_cycle_button.background_color = (0.5, 0.5, 0.5, 1)
            print("✗ Otomatik Pomodoro döngüsü KAPALI")

# ---------------- ÇALIŞMA TİMER SEKMESİ ----------------
class StudyTimerTab(BaseTimer):
    def __init__(self, settings_manager, stats_manager, telegram_notifier=None, **kwargs):
        super(StudyTimerTab, self).__init__(settings_manager, stats_manager, telegram_notifier, **kwargs)
        
        # Timer label
        self.timer_label = Label(
            text="00:00", 
            font_size=self.settings_manager.settings.get("font_size", 120),
            size_hint=(1, 0.5)
        )
        self.add_widget(self.timer_label)

        # Not girişi
        note_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), spacing=5, padding=5)
        note_layout.add_widget(Label(text="Konu:", font_size=16, size_hint=(0.2, 1)))
        self.note_input = TextInput(
            text="", 
            multiline=False, 
            hint_text="Çalıştığınız konuyu yazın...", 
            font_size=16,
            size_hint=(0.8, 1)
        )
        note_layout.add_widget(self.note_input)
        self.add_widget(note_layout)

        # Dakika girişi ve hızlı seçenekler
        input_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=5, padding=5)
        self.time_input = TextInput(
            text="25", 
            multiline=False, 
            input_filter="int", 
            hint_text="Dakika", 
            font_size=18,
            size_hint=(0.3, 1)
        )
        input_layout.add_widget(self.time_input)

        # Pomodoro ve diğer süre butonları
        for duration in [10, 15, 20, 25, 30, 45, 60]:
            btn_text = str(duration) if duration != 60 else "1s"
            btn = Button(text=btn_text, font_size=16)
            btn.bind(on_press=lambda instance, d=duration: self.set_quick_time(d))
            input_layout.add_widget(btn)
        self.add_widget(input_layout)

        # Kontrol butonları
        control_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=10, padding=5)
        self.start_button = Button(text="🎯 Başlat", font_size=18, background_color=(0.2, 0.8, 0.2, 1))
        self.pause_button = Button(text="⏸ Duraklat", font_size=18)
        self.reset_button = Button(text="🔄 Sıfırla", font_size=18)
        self.auto_cycle_button = Button(text="🔄 Oto Döngü: OFF", font_size=16, background_color=(0.5, 0.5, 0.5, 1))
        control_layout.add_widget(self.start_button)
        control_layout.add_widget(self.pause_button)
        control_layout.add_widget(self.reset_button)
        control_layout.add_widget(self.auto_cycle_button)
        self.add_widget(control_layout)

        self.start_button.bind(on_press=self.on_start)
        self.pause_button.bind(on_press=lambda x: self.pause_timer())
        self.reset_button.bind(on_press=lambda x: self.reset_timer())
        self.auto_cycle_button.bind(on_press=self.toggle_auto_cycle)

        # Hedef ve Streak Göstergesi
        goal_layout = BoxLayout(orientation="vertical", size_hint=(1, 0.1), spacing=2, padding=5)
        
        # Streak
        streak = self.stats_manager.get_streak()
        streak_text = f"🔥 {streak} gün seri" if streak > 0 else "📅 Bugün başla!"
        self.streak_label = Label(text=streak_text, font_size=14, bold=True)
        goal_layout.add_widget(self.streak_label)
        
        # Progress bar
        progress_data = self.stats_manager.get_daily_progress()
        self.progress_bar = ProgressBar(max=100, value=progress_data["pomodoros"], size_hint=(1, 0.3))
        goal_layout.add_widget(self.progress_bar)
        
        # Hedef label
        goal = self.stats_manager.stats.get("daily_goal_pomodoros", 4)
        today = self.stats_manager.get_today_stats()
        self.goal_label = Label(text=f"Hedef: {today['pomodoros']}/{goal} Pomodoro (%{progress_data['pomodoros']:.0f})", font_size=12)
        goal_layout.add_widget(self.goal_label)
        
        self.add_widget(goal_layout)

        # Bugünün istatistiği
        self.stats_label = Label(text="", font_size=14, size_hint=(1, 0.05))
        self.add_widget(self.stats_label)
        self.update_stats_display()

        self.apply_dark_mode()

    def apply_dark_mode(self):
        dark = self.settings_manager.settings.get("dark_mode", False)
        if dark:
            Window.clearcolor = (0.1, 0.1, 0.1, 1)
            self.timer_label.color = (1, 1, 1, 1)
        else:
            Window.clearcolor = (1, 1, 1, 1)
            self.timer_label.color = (0, 0, 0, 1)

    def set_quick_time(self, minutes):
        self.time_input.text = str(minutes)

    def on_start(self, instance):
        try:
            minutes = int(self.time_input.text)
        except ValueError:
            minutes = 25
        note = self.note_input.text
        self.start_timer(minutes, "study", note)

    def update_timer_display(self):
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        self.timer_label.text = f"{minutes:02d}:{seconds:02d}"
        self.timer_label.font_size = self.settings_manager.settings.get("font_size", 120)

    def update_stats_display(self):
        today = self.stats_manager.get_today_stats()
        self.stats_label.text = f"📊 Bugün: {today['minutes']} dk | {today['pomodoros']} Pomodoro"
        
        # Streak güncelle
        streak = self.stats_manager.get_streak()
        streak_text = f"🔥 {streak} gün seri" if streak > 0 else "📅 Bugün başla!"
        self.streak_label.text = streak_text
        
        # Progress bar güncelle
        progress_data = self.stats_manager.get_daily_progress()
        self.progress_bar.value = progress_data["pomodoros"]
        
        # Hedef label güncelle
        goal = self.stats_manager.stats.get("daily_goal_pomodoros", 4)
        self.goal_label.text = f"Hedef: {today['pomodoros']}/{goal} Pomodoro (%{progress_data['pomodoros']:.0f})"
    
    def toggle_auto_cycle(self, instance):
        """Otomatik Pomodoro döngüsünü aç/kapat"""
        self.auto_cycle_enabled = not self.auto_cycle_enabled
        if self.auto_cycle_enabled:
            self.auto_cycle_button.text = "🔄 Oto Döngü: ON"
            self.auto_cycle_button.background_color = (0.2, 0.8, 0.2, 1)
            self.cycle_count = 0  # Döngüyü başa al
            print("✓ Otomatik Pomodoro döngüsü AÇIK (25-5-25-5-25-5-25-30)")
        else:
            self.auto_cycle_button.text = "🔄 Oto Döngü: OFF"
            self.auto_cycle_button.background_color = (0.5, 0.5, 0.5, 1)
            print("✗ Otomatik Pomodoro döngüsü KAPALI")

    def stop_timer(self):
        super().stop_timer()
        self.update_stats_display()

# ---------------- MOLA TİMER SEKMESİ ----------------
class BreakTimerTab(BaseTimer):
    def __init__(self, settings_manager, stats_manager, telegram_notifier=None, **kwargs):
        super(BreakTimerTab, self).__init__(settings_manager, stats_manager, telegram_notifier, **kwargs)
        
        # Timer label
        self.timer_label = Label(
            text="00:00", 
            font_size=self.settings_manager.settings.get("font_size", 100),
            size_hint=(1, 0.6),
            color=(0.2, 0.6, 1, 1)
        )
        self.add_widget(self.timer_label)

        # Bilgi label
        info_label = Label(
            text="☕ Mola zamanı! Dinlenin, su için, egzersiz yapın.",
            font_size=16,
            size_hint=(1, 0.1)
        )
        self.add_widget(info_label)

        # Hızlı mola seçenekleri
        break_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=10, padding=10)
        
        breaks = [
            ("5 dk\nKısa", 5),
            ("15 dk\nOrta", 15),
            ("30 dk\nUzun", 30)
        ]
        
        for text, duration in breaks:
            btn = Button(text=text, font_size=18, background_color=(0.2, 0.6, 1, 1))
            btn.bind(on_press=lambda instance, d=duration: self.start_break(d))
            break_layout.add_widget(btn)
        
        self.add_widget(break_layout)

        # Kontrol butonları
        control_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=10, padding=5)
        self.pause_button = Button(text="⏸ Duraklat", font_size=18)
        self.reset_button = Button(text="🔄 Sıfırla", font_size=18)
        control_layout.add_widget(self.pause_button)
        control_layout.add_widget(self.reset_button)
        self.add_widget(control_layout)

        self.pause_button.bind(on_press=lambda x: self.pause_timer())
        self.reset_button.bind(on_press=lambda x: self.reset_timer())

    def start_break(self, minutes):
        self.start_timer(minutes, "break", f"{minutes} dakikalık mola")

    def update_timer_display(self):
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        self.timer_label.text = f"{minutes:02d}:{seconds:02d}"

# ---------------- DASHBOARD SEKMESİ ----------------
class DashboardTab(BoxLayout):
    def __init__(self, stats_manager, level_system=None, productivity_analyzer=None, quest_manager=None, **kwargs):
        super(DashboardTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.stats_manager = stats_manager
        self.level_system = level_system
        self.productivity_analyzer = productivity_analyzer
        self.quest_manager = quest_manager
        self.padding = 15
        self.spacing = 15
        
        # Başlık
        title = Label(text="🏠 Dashboard - Genel Bakış", font_size=28, size_hint=(1, 0.08), bold=True)
        self.add_widget(title)
        
        # Verimlilik Skoru Kartı (yeni!)
        if productivity_analyzer:
            score = productivity_analyzer.calculate_daily_score()
            score_card = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), padding=15, spacing=10)
            score_card.add_widget(Label(text="📊 Verimlilik Skoru:", font_size=20, bold=True, size_hint=(0.4, 1)))
            score_progress = ProgressBar(max=100, value=score, size_hint=(0.4, 1))
            score_label = Label(text=f"{score}/100", font_size=24, bold=True, size_hint=(0.2, 1))
            score_card.add_widget(score_progress)
            score_card.add_widget(score_label)
            self.add_widget(score_card)
        
        # Quest Tamamlama Kartı (yeni!)
        if quest_manager:
            quest_completion = quest_manager.get_completion_percentage()
            quest_card = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), padding=15, spacing=10)
            quest_card.add_widget(Label(text="🎯 Günlük Görevler:", font_size=20, bold=True, size_hint=(0.4, 1)))
            quest_progress = ProgressBar(max=100, value=quest_completion, size_hint=(0.4, 1))
            quest_label = Label(text=f"%{quest_completion} Tamamlandı", font_size=18, bold=True, size_hint=(0.2, 1))
            quest_card.add_widget(quest_progress)
            quest_card.add_widget(quest_label)
            self.add_widget(quest_card)
        
        # Level Kartı
        if level_system:
            level_card = BoxLayout(orientation="vertical", size_hint=(1, 0.12), padding=15, spacing=5)
            level_card.add_widget(Label(
                text=f"🎮 Level {level_system.get_level()} - {level_system.get_title()}", 
                font_size=20, 
                bold=True,
                size_hint=(1, 0.4)
            ))
            
            xp_box = BoxLayout(orientation="horizontal", spacing=10, size_hint=(1, 0.6))
            xp_progress = ProgressBar(max=100, value=level_system.get_xp_percentage(), size_hint=(0.7, 1))
            xp_label = Label(
                text=f"⭐ {level_system.get_xp()}/{level_system.get_xp_for_next_level(level_system.get_level())} XP ({level_system.get_xp_percentage()}%)",
                font_size=14,
                size_hint=(0.3, 1)
            )
            xp_box.add_widget(xp_progress)
            xp_box.add_widget(xp_label)
            level_card.add_widget(xp_box)
            self.add_widget(level_card)
        
        # Üst kart - Bugünkü özet
        today_card = BoxLayout(orientation="vertical", size_hint=(1, 0.2), padding=15, spacing=5)
        today = self.stats_manager.get_today_stats()
        streak = self.stats_manager.get_streak()
        progress = self.stats_manager.get_daily_progress()
        
        today_card.add_widget(Label(text="📅 BUGÜN", font_size=20, bold=True, size_hint=(1, 0.2)))
        
        stats_row = BoxLayout(orientation="horizontal", spacing=20, size_hint=(1, 0.3))
        stats_row.add_widget(Label(text=f"⏱️ {today['minutes']} dk", font_size=24, bold=True))
        stats_row.add_widget(Label(text=f"🎯 {today['pomodoros']} Pomodoro", font_size=24, bold=True))
        if streak > 0:
            stats_row.add_widget(Label(text=f"🔥 {streak} gün seri", font_size=24, bold=True))
        today_card.add_widget(stats_row)
        
        # Progress barlar
        progress_box = BoxLayout(orientation="vertical", spacing=5, size_hint=(1, 0.5))
        
        min_label = Label(text=f"Dakika Hedefi: {progress['minutes']:.0f}%", size_hint=(1, 0.3))
        progress_box.add_widget(min_label)
        min_bar = ProgressBar(max=100, value=progress['minutes'], size_hint=(1, 0.3))
        progress_box.add_widget(min_bar)
        
        pom_label = Label(text=f"Pomodoro Hedefi: {progress['pomodoros']:.0f}%", size_hint=(1, 0.3))
        progress_box.add_widget(pom_label)
        pom_bar = ProgressBar(max=100, value=progress['pomodoros'], size_hint=(1, 0.3))
        progress_box.add_widget(pom_bar)
        
        today_card.add_widget(progress_box)
        self.add_widget(today_card)
        
        # Haftalık Grafik
        graph_label = Label(text="📊 SON 7 GÜN", font_size=20, bold=True, size_hint=(1, 0.08))
        self.add_widget(graph_label)
        
        # Grafik resmi için yer tutucu
        self.graph_image = Image(size_hint=(1, 0.45))
        self.add_widget(self.graph_image)
        self.update_weekly_graph()
        
        # Hızlı İstatistikler
        quick_stats = GridLayout(cols=3, spacing=10, size_hint=(1, 0.12))
        
        week = self.stats_manager.get_week_stats()
        month = self.stats_manager.get_month_stats()
        
        quick_stats.add_widget(self.create_mini_card("📆 7 Gün", f"{week['minutes']} dk"))
        quick_stats.add_widget(self.create_mini_card("📈 30 Gün", f"{month['minutes']} dk"))
        quick_stats.add_widget(self.create_mini_card("🏆 Toplam", f"{self.stats_manager.stats['total_pomodoros']} Pom"))
        
        self.add_widget(quick_stats)
    
    def create_mini_card(self, title, value):
        card = BoxLayout(orientation="vertical", padding=5)
        card.add_widget(Label(text=title, font_size=14))
        card.add_widget(Label(text=value, font_size=18, bold=True))
        return card
    
    def update_weekly_graph(self):
        """Haftalık grafiği oluştur ve göster"""
        try:
            weekly_data = self.stats_manager.get_weekly_data()
            days = [d['day'] for d in weekly_data]
            minutes = [d['minutes'] for d in weekly_data]
            
            # Matplotlib grafiği oluştur
            plt.figure(figsize=(8, 4), facecolor='#2E2E2E')
            ax = plt.gca()
            ax.set_facecolor('#2E2E2E')
            
            # Bar chart
            bars = plt.bar(days, minutes, color='#4CAF50', edgecolor='white', linewidth=1.5)
            
            # Her barın üstüne değer yaz
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    plt.text(bar.get_x() + bar.get_width()/2., height,
                            f'{int(height)}',
                            ha='center', va='bottom', color='white', fontsize=10, fontweight='bold')
            
            plt.xlabel('Gün', color='white', fontsize=12)
            plt.ylabel('Dakika', color='white', fontsize=12)
            plt.title('Son 7 Günün Çalışma Süresi', color='white', fontsize=14, fontweight='bold')
            plt.xticks(color='white')
            plt.yticks(color='white')
            ax.spines['bottom'].set_color('white')
            ax.spines['left'].set_color('white')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.tight_layout()
            
            # Grafiği byte stream'e kaydet
            buf = BytesIO()
            plt.savefig(buf, format='png', facecolor='#2E2E2E', dpi=100)
            buf.seek(0)
            plt.close()
            
            # Geçici dosyaya kaydet
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
                tmp.write(buf.read())
                tmp_path = tmp.name
            
            # Image widget'a yükle
            self.graph_image.source = tmp_path
            self.graph_image.reload()
            
        except Exception as e:
            print(f"Grafik oluşturulurken hata: {e}")

# ---------------- ROZETLER SEKMESİ ----------------
class AchievementsTab(BoxLayout):
    def __init__(self, stats_manager, **kwargs):
        super(AchievementsTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.stats_manager = stats_manager
        self.padding = 15
        self.spacing = 10
        
        # Başlık
        title = Label(text="🏆 Başarı Rozetleri", font_size=28, size_hint=(1, 0.1), bold=True)
        self.add_widget(title)
        
        # Rozetler listesi
        scroll = ScrollView(size_hint=(1, 0.9))
        self.achievements_list = GridLayout(cols=1, size_hint_y=None, spacing=10, padding=10)
        self.achievements_list.bind(minimum_height=self.achievements_list.setter('height'))
        scroll.add_widget(self.achievements_list)
        self.add_widget(scroll)
        
        self.load_achievements()
    
    def load_achievements(self):
        """Rozetleri yükle ve göster"""
        self.achievements_list.clear_widgets()
        achievements = self.stats_manager.get_achievements()
        
        if not achievements:
            no_badge = Label(
                text="Henüz rozet kazanmadınız.\nİlk Pomodoro'nuzu tamamlayın!",
                font_size=18,
                size_hint_y=None,
                height=100
            )
            self.achievements_list.add_widget(no_badge)
        else:
            for achievement in achievements:
                badge_card = BoxLayout(
                    orientation="horizontal",
                    size_hint_y=None,
                    height=80,
                    padding=15,
                    spacing=15
                )
                
                # İkon
                icon_label = Label(
                    text=achievement['icon'],
                    font_size=48,
                    size_hint_x=0.2
                )
                badge_card.add_widget(icon_label)
                
                # Bilgi
                info_box = BoxLayout(orientation="vertical", size_hint_x=0.8)
                name_label = Label(
                    text=achievement['name'],
                    font_size=20,
                    bold=True,
                    halign='left',
                    size_hint_y=0.5
                )
                name_label.bind(size=name_label.setter('text_size'))
                info_box.add_widget(name_label)
                
                desc_label = Label(
                    text=achievement['desc'],
                    font_size=14,
                    halign='left',
                    size_hint_y=0.5
                )
                desc_label.bind(size=desc_label.setter('text_size'))
                info_box.add_widget(desc_label)
                
                badge_card.add_widget(info_box)
                self.achievements_list.add_widget(badge_card)

# ---------------- İSTATİSTİK SEKMESİ ----------------
class StatisticsTab(BoxLayout):
    def __init__(self, stats_manager, **kwargs):
        super(StatisticsTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.stats_manager = stats_manager
        
        # Başlık
        self.add_widget(Label(text="📊 Çalışma İstatistikleri", font_size=24, size_hint=(1, 0.1), bold=True))

        # İstatistik kartları
        stats_grid = GridLayout(cols=2, spacing=10, padding=10, size_hint=(1, 0.4))
        
        # Bugün
        today = self.stats_manager.get_today_stats()
        today_card = self.create_stat_card("📅 Bugün", f"{today['minutes']} dk\n{today['pomodoros']} Pomodoro")
        stats_grid.add_widget(today_card)
        
        # Bu Hafta
        week = self.stats_manager.get_week_stats()
        week_card = self.create_stat_card("📆 Bu Hafta (7 gün)", f"{week['minutes']} dk\n{week['pomodoros']} Pomodoro")
        stats_grid.add_widget(week_card)
        
        # Bu Ay
        month = self.stats_manager.get_month_stats()
        month_card = self.create_stat_card("📈 Bu Ay (30 gün)", f"{month['minutes']} dk\n{month['pomodoros']} Pomodoro")
        stats_grid.add_widget(month_card)
        
        # Toplam
        total_card = self.create_stat_card("🏆 Toplam", f"{self.stats_manager.stats['total_minutes']} dk\n{self.stats_manager.stats['total_pomodoros']} Pomodoro")
        stats_grid.add_widget(total_card)
        
        self.add_widget(stats_grid)

        # Son aktiviteler
        self.add_widget(Label(text="📝 Son Çalışmalar", font_size=18, size_hint=(1, 0.08), bold=True))
        
        scroll = ScrollView(size_hint=(1, 0.42))
        self.activity_list = BoxLayout(orientation="vertical", size_hint_y=None, spacing=5, padding=5)
        self.activity_list.bind(minimum_height=self.activity_list.setter('height'))
        scroll.add_widget(self.activity_list)
        self.add_widget(scroll)
        
        self.load_recent_activities()

    def create_stat_card(self, title, value):
        card = BoxLayout(orientation="vertical", padding=10)
        card.add_widget(Label(text=title, font_size=16, bold=True))
        card.add_widget(Label(text=value, font_size=20))
        return card

    def load_recent_activities(self):
        self.activity_list.clear_widgets()
        recent_sessions = self.stats_manager.stats["sessions"][-10:]  # Son 10 oturum
        recent_sessions.reverse()
        
        for session in recent_sessions:
            try:
                date_obj = datetime.fromisoformat(session["date"])
                date_str = date_obj.strftime("%d.%m %H:%M")
            except:
                date_str = "Bilinmeyen tarih"
            
            icon = "🎯" if session["type"] == "study" else "☕"
            text = f"{icon} {date_str} - {session['duration']}dk"
            if session.get("note"):
                text += f" - {session['note']}"
            
            lbl = Label(text=text, font_size=14, size_hint_y=None, height=30, halign="left")
            lbl.bind(size=lbl.setter('text_size'))
            self.activity_list.add_widget(lbl)

# ---------------- GÖREV YÖNETİMİ SEKMESİ ----------------
class TasksTab(BoxLayout):
    def __init__(self, task_manager, **kwargs):
        super(TasksTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.task_manager = task_manager
        
        # Başlık
        self.add_widget(Label(text="✅ Yapılacaklar Listesi", font_size=24, size_hint=(1, 0.1), bold=True))

        # Yeni görev ekleme
        add_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), spacing=5, padding=5)
        self.task_input = TextInput(
            text="",
            multiline=False,
            hint_text="Yeni görev ekle...",
            font_size=16
        )
        add_layout.add_widget(self.task_input)
        add_button = Button(text="➕ Ekle", font_size=16, size_hint=(0.25, 1))
        add_button.bind(on_press=self.add_task)
        add_layout.add_widget(add_button)
        self.add_widget(add_layout)

        # Görev listesi
        scroll = ScrollView(size_hint=(1, 0.8))
        self.task_list = BoxLayout(orientation="vertical", size_hint_y=None, spacing=5, padding=5)
        self.task_list.bind(minimum_height=self.task_list.setter('height'))
        scroll.add_widget(self.task_list)
        self.add_widget(scroll)
        
        self.load_tasks()

    def add_task(self, instance):
        task_text = self.task_input.text.strip()
        if task_text:
            self.task_manager.add_task(task_text)
            self.task_input.text = ""
            self.load_tasks()

    def load_tasks(self):
        self.task_list.clear_widgets()
        
        for i, task in enumerate(self.task_manager.tasks):
            task_layout = BoxLayout(orientation="horizontal", size_hint_y=None, height=40, spacing=5)
            
            # Checkbox
            check = CheckBox(active=task["completed"], size_hint=(0.1, 1))
            check.bind(active=lambda instance, value, idx=i: self.toggle_task(idx))
            task_layout.add_widget(check)
            
            # Görev metni
            task_text = task["text"]
            if task["completed"]:
                task_text = f"[s]{task_text}[/s]"
            lbl = Label(text=task_text, font_size=16, size_hint=(0.75, 1), halign="left", markup=True)
            lbl.bind(size=lbl.setter('text_size'))
            task_layout.add_widget(lbl)
            
            # Sil butonu
            del_btn = Button(text="🗑", font_size=16, size_hint=(0.15, 1), background_color=(1, 0.3, 0.3, 1))
            del_btn.bind(on_press=lambda instance, idx=i: self.delete_task(idx))
            task_layout.add_widget(del_btn)
            
            self.task_list.add_widget(task_layout)

    def toggle_task(self, index):
        self.task_manager.toggle_task(index)
        self.load_tasks()

    def delete_task(self, index):
        self.task_manager.remove_task(index)
        self.load_tasks()

# ---------------- AYARLAR SEKMESİ ----------------
class SettingsTab(BoxLayout):
    def __init__(self, settings_manager, app_reference, **kwargs):
        super(SettingsTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.settings_manager = settings_manager
        self.app_reference = app_reference
        
        scroll = ScrollView(size_hint=(1, 1))
        content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=10, padding=10)
        content.bind(minimum_height=content.setter('height'))

        # Başlık
        content.add_widget(Label(text="⚙️ Ayarlar", font_size=24, size_hint_y=None, height=40, bold=True))
        
        # ========== TELEGRAM CLOUD SYNC ==========
        content.add_widget(Label(text="☁️ Telegram Cloud Sync", font_size=20, size_hint_y=None, height=35, bold=True))
        
        # Sync Status
        self.sync_status_label = Label(
            text="Durum kontrol ediliyor...",
            font_size=14,
            size_hint_y=None,
            height=30,
            halign="left",
            valign="middle"
        )
        self.sync_status_label.bind(size=self.sync_status_label.setter('text_size'))
        content.add_widget(self.sync_status_label)
        
        # Sync butonları
        sync_buttons_layout = BoxLayout(orientation="horizontal", size_hint_y=None, height=50, spacing=10)
        
        # Upload butonu
        upload_btn = Button(
            text="📤 Upload",
            font_size=16,
            background_color=(0.2, 0.6, 1, 1)
        )
        upload_btn.bind(on_press=self.on_sync_upload)
        sync_buttons_layout.add_widget(upload_btn)
        
        # Download butonu
        download_btn = Button(
            text="📥 Download",
            font_size=16,
            background_color=(0.3, 0.7, 0.3, 1)
        )
        download_btn.bind(on_press=self.on_sync_download)
        sync_buttons_layout.add_widget(download_btn)
        
        # Auto Sync Toggle
        self.auto_sync_btn = Button(
            text="🔄 Auto Sync: OFF",
            font_size=16,
            background_color=(0.5, 0.5, 0.5, 1)
        )
        self.auto_sync_btn.bind(on_press=self.on_toggle_auto_sync)
        sync_buttons_layout.add_widget(self.auto_sync_btn)
        
        content.add_widget(sync_buttons_layout)
        
        # Sync durumunu güncelle
        self.update_sync_status()
        
        content.add_widget(Label(text="", size_hint_y=None, height=20))  # Spacer
        
        # ========== NORMAL AYARLAR ==========

        # Font boyutu
        content.add_widget(Label(text="Sayı Boyutu:", font_size=18, size_hint_y=None, height=30))
        self.font_slider = Slider(
            min=50, max=200,
            value=self.settings_manager.settings.get("font_size", 120),
            size_hint_y=None, height=40
        )
        self.font_slider.bind(value=self.on_font_slider_value)
        content.add_widget(self.font_slider)

        # Dark mode
        dark_layout = self.create_checkbox_setting(
            "🌙 Dark Mode",
            "dark_mode",
            False
        )
        content.add_widget(dark_layout)

        # Her zaman üstte
        ontop_layout = self.create_checkbox_setting(
            "📌 Her Zaman Üstte",
            "always_on_top",
            False
        )
        content.add_widget(ontop_layout)

        # Tik-tak sesi
        tick_layout = self.create_checkbox_setting(
            "⏰ Son 10 Saniye Uyarı Sesi",
            "enable_tick_sound",
            True
        )
        content.add_widget(tick_layout)

        # Bildirimler
        notif_layout = self.create_checkbox_setting(
            "🔔 Masaüstü Bildirimleri",
            "notification_enabled",
            True
        )
        content.add_widget(notif_layout)

        # Ses seviyesi
        content.add_widget(Label(text="🔊 Ses Seviyesi:", font_size=18, size_hint_y=None, height=30))
        self.volume_slider = Slider(
            min=0, max=1,
            value=self.settings_manager.settings.get("sound_volume", 1.0),
            size_hint_y=None, height=40
        )
        content.add_widget(self.volume_slider)

        # Kaydet butonu
        save_button = Button(
            text="💾 Ayarları Kaydet",
            font_size=20,
            size_hint_y=None,
            height=50,
            background_color=(0.2, 0.8, 0.2, 1)
        )
        save_button.bind(on_press=self.save_settings)
        content.add_widget(save_button)

        scroll.add_widget(content)
        self.add_widget(scroll)

    def create_checkbox_setting(self, label_text, setting_key, default_value):
        layout = BoxLayout(orientation="horizontal", size_hint_y=None, height=40, spacing=10)
        checkbox = CheckBox(
            active=self.settings_manager.settings.get(setting_key, default_value),
            size_hint=(0.2, 1)
        )
        setattr(self, f"{setting_key}_checkbox", checkbox)
        layout.add_widget(checkbox)
        layout.add_widget(Label(text=label_text, font_size=18, halign="left"))
        return layout

    def on_font_slider_value(self, instance, value):
        self.settings_manager.settings["font_size"] = int(value)
        # Tüm timer'ları güncelle
        if hasattr(self.app_reference, 'study_timer'):
            self.app_reference.study_timer.update_timer_display()

    def save_settings(self, instance):
        # Tüm ayarları kaydet
        self.settings_manager.update_setting("font_size", int(self.font_slider.value))
        self.settings_manager.update_setting("dark_mode", self.dark_mode_checkbox.active)
        self.settings_manager.update_setting("always_on_top", self.always_on_top_checkbox.active)
        self.settings_manager.update_setting("enable_tick_sound", self.enable_tick_sound_checkbox.active)
        self.settings_manager.update_setting("notification_enabled", self.notification_enabled_checkbox.active)
        self.settings_manager.update_setting("sound_volume", self.volume_slider.value)
        
        # Dark mode uygula
        if hasattr(self.app_reference, 'study_timer'):
            self.app_reference.study_timer.apply_dark_mode()
        
        # Her zaman üstte
        Window.always_on_top = self.always_on_top_checkbox.active
        
        popup = Popup(
            title="✅ Başarılı",
            content=Label(text="Ayarlar kaydedildi!"),
            size_hint=(0.5, 0.3)
        )
        popup.open()
    
    def update_sync_status(self):
        """Sync durumunu güncelle"""
        if not hasattr(self.app_reference, 'telegram_sync'):
            self.sync_status_label.text = "❌ Telegram sync modülü yüklenemedi"
            return
        
        status = self.app_reference.telegram_sync.get_sync_status()
        
        if not status.get("configured"):
            self.sync_status_label.text = "⚠️ Bot yapılandırılmamış (settings.json kontrol edin)"
            return
        
        status_text = "✅ Yapılandırılmış"
        
        if status.get("last_sync"):
            status_text += f" | Son sync: {status.get('last_sync_ago', 'Bilinmiyor')}"
        else:
            status_text += " | Henüz sync yapılmadı"
        
        if status.get("auto_sync_enabled"):
            status_text += f" | Auto: Aktif ({status.get('sync_interval', 300)}s)"
            self.auto_sync_btn.text = "🔄 Auto Sync: ON"
            self.auto_sync_btn.background_color = (0.2, 0.8, 0.2, 1)
        else:
            status_text += " | Auto: Pasif"
            self.auto_sync_btn.text = "🔄 Auto Sync: OFF"
            self.auto_sync_btn.background_color = (0.5, 0.5, 0.5, 1)
        
        self.sync_status_label.text = status_text
    
    def on_sync_upload(self, instance):
        """Manuel upload"""
        if not hasattr(self.app_reference, 'telegram_sync'):
            self.show_popup("❌ Hata", "Telegram sync modülü yüklenemedi")
            return
        
        # Önce ayarları kaydet
        self.settings_manager.save_settings()
        
        popup = Popup(
            title="📤 Yükleniyor...",
            content=Label(text="Dosyalar Telegram'a yükleniyor...\nLütfen bekleyin."),
            size_hint=(0.6, 0.3)
        )
        popup.open()
        
        # Thread'de upload yap (UI donmasın)
        def do_upload():
            success, results = self.app_reference.telegram_sync.sync_upload()
            
            # UI thread'de sonuçları göster
            from kivy.clock import Clock
            def show_results(dt):
                popup.dismiss()
                
                if success:
                    message = "✅ Upload Başarılı!\n\n"
                    for file, result in results.items():
                        message += f"{file}: {result}\n"
                    self.show_popup("📤 Upload Tamamlandı", message)
                    self.update_sync_status()
                else:
                    self.show_popup("❌ Upload Hatası", str(results))
            
            Clock.schedule_once(show_results, 0)
        
        threading.Thread(target=do_upload, daemon=True).start()
    
    def on_sync_download(self, instance):
        """Manuel download"""
        if not hasattr(self.app_reference, 'telegram_sync'):
            self.show_popup("❌ Hata", "Telegram sync modülü yüklenemedi")
            return
        
        popup = Popup(
            title="📥 İndiriliyor...",
            content=Label(text="Dosyalar Telegram'dan indiriliyor...\nLütfen bekleyin."),
            size_hint=(0.6, 0.3)
        )
        popup.open()
        
        # Thread'de download yap
        def do_download():
            success, results = self.app_reference.telegram_sync.sync_download()
            
            # UI thread'de sonuçları göster
            from kivy.clock import Clock
            def show_results(dt):
                popup.dismiss()
                
                if success:
                    message = "✅ Download Başarılı!\n\n"
                    for file, result in results.items():
                        message += f"{file}: {result}\n"
                    message += "\n⚠️ Uygulamayı yeniden başlatmanız önerilir."
                    self.show_popup("📥 Download Tamamlandı", message)
                    self.update_sync_status()
                else:
                    self.show_popup("❌ Download Hatası", str(results))
            
            Clock.schedule_once(show_results, 0)
        
        threading.Thread(target=do_download, daemon=True).start()
    
    def on_toggle_auto_sync(self, instance):
        """Otomatik sync aç/kapat"""
        if not hasattr(self.app_reference, 'telegram_sync'):
            self.show_popup("❌ Hata", "Telegram sync modülü yüklenemedi")
            return
        
        status = self.app_reference.telegram_sync.get_sync_status()
        
        if status.get("auto_sync_enabled"):
            # Kapat
            success, msg = self.app_reference.telegram_sync.stop_auto_sync()
            self.show_popup("🔄 Auto Sync", msg)
        else:
            # Aç
            success, msg = self.app_reference.telegram_sync.start_auto_sync()
            self.show_popup("🔄 Auto Sync", msg)
        
        self.update_sync_status()
    
    def show_popup(self, title, message):
        """Basit popup göster"""
        popup = Popup(
            title=title,
            content=Label(text=message, halign="left", valign="top"),
            size_hint=(0.7, 0.5)
        )
        popup.content.bind(size=popup.content.setter('text_size'))
        popup.open()

# ---------------- TAB PANEL ----------------
class MyTabbedPanel(TabbedPanel):
    def __init__(self, settings_manager, stats_manager, task_manager, telegram_notifier, app_reference, **kwargs):
        super(MyTabbedPanel, self).__init__(**kwargs)
        self.do_default_tab = False

        # Timer sekmesi (Ana Sayfa - Çalışma ve Mola birlikte)
        self.study_timer = UnifiedTimerTab(
            settings_manager, 
            stats_manager, 
            telegram_notifier,
            level_system=app_reference.level_system,
            health_reminders=app_reference.health_reminders,
            quest_manager=app_reference.quest_manager
        )
        timer_tab = TabbedPanelItem(text="⏱️ Sayaç")
        timer_tab.add_widget(self.study_timer)
        self.add_widget(timer_tab)

        # Dashboard sekmesi
        dashboard_tab = DashboardTab(
            stats_manager, 
            level_system=app_reference.level_system,
            productivity_analyzer=app_reference.productivity_analyzer,
            quest_manager=app_reference.quest_manager
        )
        dashboard_tab_item = TabbedPanelItem(text="🏠 Dashboard")
        dashboard_tab_item.add_widget(dashboard_tab)
        self.add_widget(dashboard_tab_item)

        # İstatistikler sekmesi
        stats_tab = StatisticsTab(stats_manager)
        stats_tab_item = TabbedPanelItem(text="📊 İstatistikler")
        stats_tab_item.add_widget(stats_tab)
        self.add_widget(stats_tab_item)
        
        # Rozetler sekmesi
        achievements_tab = AchievementsTab(stats_manager)
        achievements_tab_item = TabbedPanelItem(text="🏆 Rozetler")
        achievements_tab_item.add_widget(achievements_tab)
        self.add_widget(achievements_tab_item)

        # Görevler sekmesi
        tasks_tab = TasksTab(task_manager)
        tasks_tab_item = TabbedPanelItem(text="✅ Görevler")
        tasks_tab_item.add_widget(tasks_tab)
        self.add_widget(tasks_tab_item)

        # Ayarlar sekmesi
        settings_tab = SettingsTab(settings_manager, app_reference)
        settings_tab_item = TabbedPanelItem(text="⚙️ Ayarlar")
        settings_tab_item.add_widget(settings_tab)
        self.add_widget(settings_tab_item)

# ---------------- UYGULAMA ----------------
class TimerApp(App):
    def __init__(self, **kwargs):
        super(TimerApp, self).__init__(**kwargs)
        self.settings_manager = SettingsManager()
        self.stats_manager = StatisticsManager()
        self.task_manager = TaskManager()
        self.telegram_notifier = TelegramNotifier()
        
        # Yeni sistemleri başlat
        self.level_system = LevelSystem()
        self.health_reminders = HealthReminders()
        self.theme_manager = ThemeManager()
        self.quest_manager = QuestManager()
        self.productivity_analyzer = ProductivityAnalyzer(self.stats_manager)
        self.cycle_manager = CyclePresetManager()
        
        # Telegram Cloud Sync başlat
        telegram_config = self.settings_manager.get_telegram_config()
        self.telegram_sync = TelegramCloudSync(
            bot_token=telegram_config.get("bot_token"),
            chat_id=telegram_config.get("chat_id")
        )
        
        # Otomatik sync durumunu kontrol et
        sync_status = self.telegram_sync.get_sync_status()
        if sync_status.get("auto_sync_enabled"):
            self.telegram_sync.start_auto_sync()
            print("🔄 Otomatik senkronizasyon aktif!")
        
        # Telegram durumunu yazdır
        if self.telegram_notifier.enabled:
            print("✓ Telegram bildirimleri aktif!")
        else:
            print("✗ Telegram bildirimleri pasif (telegram_config.json dosyasını yapılandırın)")
        
        print(f"🎮 Seviye: {self.level_system.get_level()} - {self.level_system.get_title()}")
        print(f"⭐ XP: {self.level_system.get_xp()}/{self.level_system.get_xp_for_next_level(self.level_system.get_level())}")
        print(f"📊 Verimlilik Skoru: {self.productivity_analyzer.calculate_daily_score()}/100")
        print(f"🎯 Günlük Görevler: %{self.quest_manager.get_completion_percentage()} tamamlandı")

    def build(self):
        # Dark mode ayarı
        if self.settings_manager.settings.get("dark_mode", False):
            Window.clearcolor = (0.1, 0.1, 0.1, 1)
        else:
            Window.clearcolor = (1, 1, 1, 1)
        
        # Her zaman üstte
        Window.always_on_top = self.settings_manager.settings.get("always_on_top", False)
        
        # Pencere boyutu
        Window.size = (800, 600)
        
        # Klavye dinleyicisi ekle
        Window.bind(on_keyboard=self.on_keyboard)
        
        panel = MyTabbedPanel(self.settings_manager, self.stats_manager, self.task_manager, self.telegram_notifier, self)
        self.study_timer = panel.study_timer  # Referans tut
        self.panel = panel  # Panel referansı
        return panel
    
    def on_keyboard(self, window, key, scancode, codepoint, modifier):
        """Klavye kısayolları"""
        # Space tuşu - Başlat/Duraklat
        if key == 32:  # Space
            if self.study_timer.timer_event:
                self.study_timer.pause_timer()
                print("⏯️ Timer duraklatıldı/devam ettirildi")
            return True
        
        # R tuşu - Reset
        elif codepoint == 'r' or codepoint == 'R':
            self.study_timer.reset_timer()
            print("🔄 Timer sıfırlandı")
            return True
        
        # T tuşu - Timer (Ana Sayfa - Sayaç)
        elif codepoint == 't' or codepoint == 'T':
            if len(self.panel.tab_list) > 0:
                self.panel.switch_to(self.panel.tab_list[0])
                print("⏱️ Sayaç sekmesine geçildi")
            return True
        
        # D tuşu - Dashboard
        elif codepoint == 'd' or codepoint == 'D':
            if len(self.panel.tab_list) > 1:
                self.panel.switch_to(self.panel.tab_list[1])
                print("🏠 Dashboard sekmesine geçildi")
            return True
        
        # S tuşu - İstatistikler
        elif codepoint == 's' or codepoint == 'S':
            if len(self.panel.tab_list) > 2:
                self.panel.switch_to(self.panel.tab_list[2])
                print("📊 İstatistikler sekmesine geçildi")
            return True
        
        # A tuşu - Rozetler (Achievements)
        elif codepoint == 'a' or codepoint == 'A':
            if len(self.panel.tab_list) > 3:
                self.panel.switch_to(self.panel.tab_list[3])
                print("🏆 Rozetler sekmesine geçildi")
            return True
        
        # G tuşu - Görevler (Goals/Tasks)
        elif codepoint == 'g' or codepoint == 'G':
            if len(self.panel.tab_list) > 4:
                self.panel.switch_to(self.panel.tab_list[4])
                print("✅ Görevler sekmesine geçildi")
            return True
        
        return False

if __name__ == '__main__':
    TimerApp().run()
