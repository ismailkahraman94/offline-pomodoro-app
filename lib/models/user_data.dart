class UserStats {
  int totalSessions;
  int totalMinutes;
  int streak;
  int maxStreak;
  int level;
  int xp;
  int nextLevelXp;

  UserStats({
    this.totalSessions = 0,
    this.totalMinutes = 0,
    this.streak = 0,
    this.maxStreak = 0,
    this.level = 1,
    this.xp = 0,
    this.nextLevelXp = 100,
  });

  Map<String, dynamic> toJson() => {
    'totalSessions': totalSessions,
    'totalMinutes': totalMinutes,
    'streak': streak,
    'maxStreak': maxStreak,
    'level': level,
    'xp': xp,
    'nextLevelXp': nextLevelXp,
  };

  factory UserStats.fromJson(Map<String, dynamic> json) => UserStats(
    totalSessions: json['totalSessions'] ?? 0,
    totalMinutes: json['totalMinutes'] ?? 0,
    streak: json['streak'] ?? 0,
    maxStreak: json['maxStreak'] ?? 0,
    level: json['level'] ?? 1,
    xp: json['xp'] ?? 0,
    nextLevelXp: json['nextLevelXp'] ?? 100,
  );
}

class HealthData {
  int currentHealth;
  int maxHealth;
  DateTime? lastWaterReminder;
  DateTime? lastEyeReminder;

  HealthData({
    this.currentHealth = 100,
    this.maxHealth = 100,
    this.lastWaterReminder,
    this.lastEyeReminder,
  });

  Map<String, dynamic> toJson() => {
    'currentHealth': currentHealth,
    'maxHealth': maxHealth,
    'lastWaterReminder': lastWaterReminder?.toIso8601String(),
    'lastEyeReminder': lastEyeReminder?.toIso8601String(),
  };

  factory HealthData.fromJson(Map<String, dynamic> json) => HealthData(
    currentHealth: json['currentHealth'] ?? 100,
    maxHealth: json['maxHealth'] ?? 100,
    lastWaterReminder: json['lastWaterReminder'] != null
        ? DateTime.parse(json['lastWaterReminder'])
        : null,
    lastEyeReminder: json['lastEyeReminder'] != null
        ? DateTime.parse(json['lastEyeReminder'])
        : null,
  );
}

class Quest {
  String id;
  String title;
  String description;
  int target;
  int current;
  int xpReward;
  bool completed;

  Quest({
    required this.id,
    required this.title,
    required this.description,
    required this.target,
    this.current = 0,
    required this.xpReward,
    this.completed = false,
  });

  Map<String, dynamic> toJson() => {
    'id': id,
    'title': title,
    'description': description,
    'target': target,
    'current': current,
    'xpReward': xpReward,
    'completed': completed,
  };

  factory Quest.fromJson(Map<String, dynamic> json) => Quest(
    id: json['id'],
    title: json['title'],
    description: json['description'],
    target: json['target'],
    current: json['current'] ?? 0,
    xpReward: json['xpReward'],
    completed: json['completed'] ?? false,
  );
}

class PomodoroSession {
  DateTime date;
  int duration;
  int focusScore;
  bool isWork;
  String note;

  PomodoroSession({
    required this.date,
    required this.duration,
    required this.focusScore,
    required this.isWork,
    this.note = '',
  });

  Map<String, dynamic> toJson() => {
    'date': date.toIso8601String(),
    'duration': duration,
    'focusScore': focusScore,
    'isWork': isWork,
    'note': note,
  };

  factory PomodoroSession.fromJson(Map<String, dynamic> json) =>
      PomodoroSession(
        date: DateTime.parse(json['date']),
        duration: json['duration'],
        focusScore: json['focusScore'],
        isWork: json['isWork'],
        note: json['note'] ?? '',
      );
}

class Achievement {
  String id;
  String title;
  String description;
  String icon;
  bool unlocked;
  int? requiredValue; // Kilidi açmak için gereken değer (örn: 10 pomodoro)

  Achievement({
    required this.id,
    required this.title,
    required this.description,
    required this.icon,
    this.unlocked = false,
    this.requiredValue,
  });

  Map<String, dynamic> toJson() => {
    'id': id,
    'title': title,
    'description': description,
    'icon': icon,
    'unlocked': unlocked,
    'requiredValue': requiredValue,
  };

  factory Achievement.fromJson(Map<String, dynamic> json) => Achievement(
    id: json['id'],
    title: json['title'],
    description: json['description'],
    icon: json['icon'],
    unlocked: json['unlocked'] ?? false,
    requiredValue: json['requiredValue'],
  );

  // Python'daki tüm achievement'lar
  static List<Achievement> getAllAchievements() {
    return [
      // Pomodoro Rozetleri
      Achievement(
        id: 'first_step',
        title: 'İlk Adım',
        description: 'İlk Pomodoro\'nu tamamladın!',
        icon: '🎯',
        requiredValue: 1,
      ),
      Achievement(
        id: 'beginner',
        title: 'Başlangıç',
        description: '10 Pomodoro tamamlandı',
        icon: '⭐',
        requiredValue: 10,
      ),
      Achievement(
        id: 'experienced',
        title: 'Deneyimli',
        description: '50 Pomodoro tamamlandı',
        icon: '🌟',
        requiredValue: 50,
      ),
      Achievement(
        id: 'expert',
        title: 'Uzman',
        description: '100 Pomodoro tamamlandı',
        icon: '💎',
        requiredValue: 100,
      ),
      Achievement(
        id: 'master',
        title: 'Master',
        description: '250 Pomodoro tamamlandı',
        icon: '👑',
        requiredValue: 250,
      ),
      // Süre Rozetleri
      Achievement(
        id: 'first_hour',
        title: 'İlk Saat',
        description: '1 saat çalıştın',
        icon: '⏰',
        requiredValue: 60,
      ),
      Achievement(
        id: 'determined',
        title: 'Kararlı',
        description: '10 saat çalıştın',
        icon: '💪',
        requiredValue: 600,
      ),
      Achievement(
        id: 'persistent',
        title: 'Azimli',
        description: '50 saat çalıştın',
        icon: '🔥',
        requiredValue: 3000,
      ),
      Achievement(
        id: 'legend',
        title: 'Efsane',
        description: '100 saat çalıştın',
        icon: '🏆',
        requiredValue: 6000,
      ),
      // Streak Rozetleri
      Achievement(
        id: 'streak_3',
        title: '3 Günlük Seri',
        description: '3 gün üst üste çalış',
        icon: '🔥',
        requiredValue: 3,
      ),
      Achievement(
        id: 'streak_7',
        title: 'Haftalık Şampiyon',
        description: '7 gün üst üste çalış',
        icon: '🏅',
        requiredValue: 7,
      ),
      Achievement(
        id: 'streak_30',
        title: 'Aylık Kahraman',
        description: '30 gün üst üste çalış',
        icon: '🎖️',
        requiredValue: 30,
      ),
    ];
  }
}

class AppSettings {
  int workDuration;
  int shortBreakDuration;
  int longBreakDuration;
  bool soundEnabled;
  bool notificationsEnabled;
  String theme;
  int dailyGoalMinutes;
  int dailyGoalPomodoros;
  double soundVolume; // 0.0 - 1.0
  bool autoStartBreak; // Mola otomatik başlasın mı
  bool tickSoundEnabled; // Her saniye tik sesi

  AppSettings({
    this.workDuration = 25,
    this.shortBreakDuration = 5,
    this.longBreakDuration = 15,
    this.soundEnabled = true,
    this.notificationsEnabled = true,
    this.theme = 'red',
    this.dailyGoalMinutes = 120,
    this.dailyGoalPomodoros = 4,
    this.soundVolume = 1.0,
    this.autoStartBreak = false,
    this.tickSoundEnabled = false,
  });

  Map<String, dynamic> toJson() => {
    'workDuration': workDuration,
    'shortBreakDuration': shortBreakDuration,
    'longBreakDuration': longBreakDuration,
    'soundEnabled': soundEnabled,
    'notificationsEnabled': notificationsEnabled,
    'theme': theme,
    'dailyGoalMinutes': dailyGoalMinutes,
    'dailyGoalPomodoros': dailyGoalPomodoros,
    'soundVolume': soundVolume,
    'autoStartBreak': autoStartBreak,
    'tickSoundEnabled': tickSoundEnabled,
  };

  factory AppSettings.fromJson(Map<String, dynamic> json) => AppSettings(
    workDuration: json['workDuration'] ?? 25,
    shortBreakDuration: json['shortBreakDuration'] ?? 5,
    longBreakDuration: json['longBreakDuration'] ?? 15,
    soundEnabled: json['soundEnabled'] ?? true,
    notificationsEnabled: json['notificationsEnabled'] ?? true,
    theme: json['theme'] ?? 'red',
    dailyGoalMinutes: json['dailyGoalMinutes'] ?? 120,
    dailyGoalPomodoros: json['dailyGoalPomodoros'] ?? 4,
    soundVolume: (json['soundVolume'] ?? 1.0).toDouble(),
    autoStartBreak: json['autoStartBreak'] ?? false,
    tickSoundEnabled: json['tickSoundEnabled'] ?? false,
  );
}

// Günlük istatistikler için model
class DailyStats {
  String date; // YYYY-MM-DD
  int minutes;
  int pomodoros;

  DailyStats({required this.date, this.minutes = 0, this.pomodoros = 0});

  Map<String, dynamic> toJson() => {
    'date': date,
    'minutes': minutes,
    'pomodoros': pomodoros,
  };

  factory DailyStats.fromJson(Map<String, dynamic> json) => DailyStats(
    date: json['date'],
    minutes: json['minutes'] ?? 0,
    pomodoros: json['pomodoros'] ?? 0,
  );
}

// Görev listesi için model
class Task {
  String text;
  bool completed;
  DateTime created;

  Task({required this.text, this.completed = false, DateTime? created})
    : created = created ?? DateTime.now();

  Map<String, dynamic> toJson() => {
    'text': text,
    'completed': completed,
    'created': created.toIso8601String(),
  };

  factory Task.fromJson(Map<String, dynamic> json) => Task(
    text: json['text'],
    completed: json['completed'] ?? false,
    created: json['created'] != null
        ? DateTime.parse(json['created'])
        : DateTime.now(),
  );
}

// Çalışma döngüsü preset'leri
class CyclePreset {
  String id;
  String name;
  String description;
  List<int> cycle; // [work, break, work, break, ...]

  CyclePreset({
    required this.id,
    required this.name,
    required this.description,
    required this.cycle,
  });

  static List<CyclePreset> getPresets() {
    return [
      CyclePreset(
        id: 'classic',
        name: '🍅 Klasik Pomodoro',
        description: '25dk çalış, 5dk mola, 4 döngü sonra 15dk uzun mola',
        cycle: [25, 5, 25, 5, 25, 5, 25, 15],
      ),
      CyclePreset(
        id: 'ultra_short',
        name: '⚡ Ultra Kısa',
        description: '15dk çalış, 3dk mola',
        cycle: [15, 3, 15, 3, 15, 10],
      ),
      CyclePreset(
        id: 'long_focus',
        name: '🎯 Uzun Odaklanma',
        description: '50dk çalış, 10dk mola',
        cycle: [50, 10, 50, 10, 50, 20],
      ),
      CyclePreset(
        id: 'balanced',
        name: '⚖️ Dengeli',
        description: '30dk çalış, 10dk mola',
        cycle: [30, 10, 30, 10, 30, 15],
      ),
      CyclePreset(
        id: 'sprint',
        name: '🏃 Sprint',
        description: '20dk çalış, 5dk mola, hızlı döngü',
        cycle: [20, 5, 20, 5, 20, 5, 20, 15],
      ),
    ];
  }
}
