import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../models/user_data.dart';

class DataManager {
  static Future<UserStats> loadUserStats() async {
    final prefs = await SharedPreferences.getInstance();
    final data = prefs.getString('user_stats');
    if (data != null) {
      return UserStats.fromJson(jsonDecode(data));
    }
    return UserStats();
  }

  static Future<void> saveUserStats(UserStats stats) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('user_stats', jsonEncode(stats.toJson()));
  }

  static Future<HealthData> loadHealthData() async {
    final prefs = await SharedPreferences.getInstance();
    final data = prefs.getString('health_data');
    if (data != null) {
      return HealthData.fromJson(jsonDecode(data));
    }
    return HealthData();
  }

  static Future<void> saveHealthData(HealthData health) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('health_data', jsonEncode(health.toJson()));
  }

  static Future<List<Quest>> loadQuests() async {
    final prefs = await SharedPreferences.getInstance();
    final data = prefs.getString('quests_data');
    if (data != null) {
      final List<dynamic> jsonList = jsonDecode(data);
      return jsonList.map((json) => Quest.fromJson(json)).toList();
    }
    return _getDefaultQuests();
  }

  static Future<void> saveQuests(List<Quest> quests) async {
    final prefs = await SharedPreferences.getInstance();
    final jsonList = quests.map((q) => q.toJson()).toList();
    await prefs.setString('quests_data', jsonEncode(jsonList));
  }

  static Future<List<PomodoroSession>> loadSessions() async {
    final prefs = await SharedPreferences.getInstance();
    final data = prefs.getString('sessions_data');
    if (data != null) {
      final List<dynamic> jsonList = jsonDecode(data);
      return jsonList.map((json) => PomodoroSession.fromJson(json)).toList();
    }
    return [];
  }

  static Future<void> saveSessions(List<PomodoroSession> sessions) async {
    final prefs = await SharedPreferences.getInstance();
    final jsonList = sessions.map((s) => s.toJson()).toList();
    await prefs.setString('sessions_data', jsonEncode(jsonList));
  }

  static Future<List<Achievement>> loadAchievements() async {
    final prefs = await SharedPreferences.getInstance();
    final data = prefs.getString('achievements_data');
    if (data != null) {
      final List<dynamic> jsonList = jsonDecode(data);
      return jsonList.map((json) => Achievement.fromJson(json)).toList();
    }
    return _getDefaultAchievements();
  }

  static Future<void> saveAchievements(List<Achievement> achievements) async {
    final prefs = await SharedPreferences.getInstance();
    final jsonList = achievements.map((a) => a.toJson()).toList();
    await prefs.setString('achievements_data', jsonEncode(jsonList));
  }

  static Future<AppSettings> loadSettings() async {
    final prefs = await SharedPreferences.getInstance();
    final data = prefs.getString('app_settings');
    if (data != null) {
      return AppSettings.fromJson(jsonDecode(data));
    }
    // İlk kurulum
    final settings = AppSettings();
    await saveSettings(settings);
    return settings;
  }

  static Future<void> saveSettings(AppSettings settings) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('app_settings', jsonEncode(settings.toJson()));
  }

  static List<Quest> _getDefaultQuests() {
    return [
      Quest(
        id: 'daily_1',
        title: '🎯 İlk Pomodoro',
        description: '1 Pomodoro tamamla',
        target: 1,
        xpReward: 50,
      ),
      Quest(
        id: 'daily_2',
        title: '🔥 Çalışkan',
        description: '3 Pomodoro tamamla',
        target: 3,
        xpReward: 100,
      ),
      Quest(
        id: 'daily_3',
        title: '⚡ Süper Odaklı',
        description: '5 Pomodoro tamamla',
        target: 5,
        xpReward: 200,
      ),
      Quest(
        id: 'daily_4',
        title: '🏆 Ustalaş',
        description: '10 Pomodoro tamamla',
        target: 10,
        xpReward: 500,
      ),
    ];
  }

  static List<Achievement> _getDefaultAchievements() {
    return [
      Achievement(
        id: 'first_session',
        title: '🎯 İlk Adım',
        description: 'İlk Pomodoro\'nu tamamla',
        icon: '🎯',
      ),
      Achievement(
        id: 'streak_7',
        title: '🔥 Haftalık Isınma',
        description: '7 günlük streak elde et',
        icon: '🔥',
      ),
      Achievement(
        id: 'level_5',
        title: '⭐ Yükselen Yıldız',
        description: 'Level 5\'e ulaş',
        icon: '⭐',
      ),
      Achievement(
        id: 'total_50',
        title: '💯 Yarım Yüz',
        description: '50 Pomodoro tamamla',
        icon: '💯',
      ),
      Achievement(
        id: 'total_100',
        title: '🏆 Yüzün Emektarı',
        description: '100 Pomodoro tamamla',
        icon: '🏆',
      ),
      Achievement(
        id: 'level_10',
        title: '👑 Efsane',
        description: 'Level 10\'a ulaş',
        icon: '👑',
      ),
    ];
  }

  // Günlük istatistikler
  static Future<List<DailyStats>> loadDailyStats() async {
    final prefs = await SharedPreferences.getInstance();
    final data = prefs.getString('daily_stats');
    if (data != null) {
      final List<dynamic> jsonList = jsonDecode(data);
      return jsonList.map((json) => DailyStats.fromJson(json)).toList();
    }
    return [];
  }

  static Future<void> saveDailyStats(List<DailyStats> stats) async {
    final prefs = await SharedPreferences.getInstance();
    final jsonList = stats.map((s) => s.toJson()).toList();
    await prefs.setString('daily_stats', jsonEncode(jsonList));
  }

  static Future<DailyStats> getTodayStats() async {
    final today = DateTime.now();
    final dateStr =
        '${today.year}-${today.month.toString().padLeft(2, '0')}-${today.day.toString().padLeft(2, '0')}';
    final allStats = await loadDailyStats();
    final todayStats = allStats.where((s) => s.date == dateStr).toList();
    if (todayStats.isEmpty) {
      return DailyStats(date: dateStr);
    }
    return todayStats.first;
  }

  static Future<void> updateTodayStats(int minutes, int pomodoros) async {
    final today = DateTime.now();
    final dateStr =
        '${today.year}-${today.month.toString().padLeft(2, '0')}-${today.day.toString().padLeft(2, '0')}';
    final allStats = await loadDailyStats();

    final index = allStats.indexWhere((s) => s.date == dateStr);
    if (index != -1) {
      allStats[index].minutes += minutes;
      allStats[index].pomodoros += pomodoros;
    } else {
      allStats.add(
        DailyStats(date: dateStr, minutes: minutes, pomodoros: pomodoros),
      );
    }

    await saveDailyStats(allStats);
  }

  static Future<Map<String, int>> getWeekStats() async {
    final allStats = await loadDailyStats();
    int totalMinutes = 0;
    int totalPomodoros = 0;

    for (var i = 0; i < 7; i++) {
      final date = DateTime.now().subtract(Duration(days: i));
      final dateStr =
          '${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}';
      final dayStats = allStats.where((s) => s.date == dateStr).toList();
      if (dayStats.isNotEmpty) {
        totalMinutes += dayStats.first.minutes;
        totalPomodoros += dayStats.first.pomodoros;
      }
    }

    return {'minutes': totalMinutes, 'pomodoros': totalPomodoros};
  }

  static Future<Map<String, int>> getMonthStats() async {
    final allStats = await loadDailyStats();
    int totalMinutes = 0;
    int totalPomodoros = 0;

    for (var i = 0; i < 30; i++) {
      final date = DateTime.now().subtract(Duration(days: i));
      final dateStr =
          '${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}';
      final dayStats = allStats.where((s) => s.date == dateStr).toList();
      if (dayStats.isNotEmpty) {
        totalMinutes += dayStats.first.minutes;
        totalPomodoros += dayStats.first.pomodoros;
      }
    }

    return {'minutes': totalMinutes, 'pomodoros': totalPomodoros};
  }

  // CSV Export
  static String exportSessionsToCSV(List<PomodoroSession> sessions) {
    final buffer = StringBuffer();
    buffer.writeln('Tarih,Süre (dk),Odaklanma (%),Tür,Not');

    for (var session in sessions) {
      final date =
          '${session.date.year}-${session.date.month.toString().padLeft(2, '0')}-${session.date.day.toString().padLeft(2, '0')} ${session.date.hour}:${session.date.minute.toString().padLeft(2, '0')}';
      final type = session.isWork ? 'Çalışma' : 'Mola';
      buffer.writeln(
        '$date,${session.duration},${session.focusScore},$type,"${session.note}"',
      );
    }

    return buffer.toString();
  }

  // Backup - Tüm verileri JSON olarak dışa aktar
  static Future<Map<String, dynamic>> createBackup() async {
    final stats = await loadUserStats();
    final health = await loadHealthData();
    final quests = await loadQuests();
    final sessions = await loadSessions();
    final achievements = await loadAchievements();
    final settings = await loadSettings();
    final dailyStats = await loadDailyStats();

    return {
      'version': '1.0',
      'timestamp': DateTime.now().toIso8601String(),
      'stats': stats.toJson(),
      'health': health.toJson(),
      'quests': quests.map((q) => q.toJson()).toList(),
      'sessions': sessions.map((s) => s.toJson()).toList(),
      'achievements': achievements.map((a) => a.toJson()).toList(),
      'settings': settings.toJson(),
      'dailyStats': dailyStats.map((s) => s.toJson()).toList(),
    };
  }

  // Restore - JSON'dan verileri geri yükle
  static Future<bool> restoreBackup(Map<String, dynamic> backup) async {
    try {
      if (backup['stats'] != null) {
        await saveUserStats(UserStats.fromJson(backup['stats']));
      }
      if (backup['health'] != null) {
        await saveHealthData(HealthData.fromJson(backup['health']));
      }
      if (backup['quests'] != null) {
        final quests = (backup['quests'] as List)
            .map((q) => Quest.fromJson(q))
            .toList();
        await saveQuests(quests);
      }
      if (backup['sessions'] != null) {
        final sessions = (backup['sessions'] as List)
            .map((s) => PomodoroSession.fromJson(s))
            .toList();
        await saveSessions(sessions);
      }
      if (backup['achievements'] != null) {
        final achievements = (backup['achievements'] as List)
            .map((a) => Achievement.fromJson(a))
            .toList();
        await saveAchievements(achievements);
      }
      if (backup['settings'] != null) {
        await saveSettings(AppSettings.fromJson(backup['settings']));
      }
      if (backup['dailyStats'] != null) {
        final dailyStats = (backup['dailyStats'] as List)
            .map((s) => DailyStats.fromJson(s))
            .toList();
        await saveDailyStats(dailyStats);
      }
      return true;
    } catch (e) {
      print('Restore error: $e');
      return false;
    }
  }
}
