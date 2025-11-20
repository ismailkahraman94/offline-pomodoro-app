import 'dart:async';
import 'package:flutter/material.dart';
import 'package:audioplayers/audioplayers.dart';
import '../models/user_data.dart';
import '../services/data_manager.dart';
import '../utils/theme_colors.dart';

class HomeScreen extends StatefulWidget {
  final UserStats stats;
  final HealthData health;
  final List<Quest> quests;
  final List<PomodoroSession> sessions;
  final List<Achievement> achievements;
  final AppSettings settings;
  final AudioPlayer audioPlayer;
  final VoidCallback onDataChanged;

  const HomeScreen({
    super.key,
    required this.stats,
    required this.health,
    required this.quests,
    required this.sessions,
    required this.achievements,
    required this.settings,
    required this.audioPlayer,
    required this.onDataChanged,
  });

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  Timer? _timer;
  int _remainingSeconds = 0;
  bool _isRunning = false;
  bool _isWorkMode = true;
  int _sessionCount = 0;

  @override
  void initState() {
    super.initState();
    _remainingSeconds = widget.settings.workDuration * 60;
    _checkHealthReminders();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  void _checkHealthReminders() {
    final now = DateTime.now();

    // Su içme hatırlatıcısı - her 60 dakikada bir
    if (widget.health.lastWaterReminder == null ||
        now.difference(widget.health.lastWaterReminder!).inMinutes >= 60) {
      Future.delayed(const Duration(seconds: 2), () {
        if (mounted) {
          _showNotification('💧 Su içmeyi unutma! Vücudun için önemli.');
          widget.health.lastWaterReminder = now;
          DataManager.saveHealthData(widget.health);
        }
      });
    }

    // Göz dinlendirme hatırlatıcısı - her 20 dakikada bir
    if (widget.health.lastEyeReminder == null ||
        now.difference(widget.health.lastEyeReminder!).inMinutes >= 20) {
      Future.delayed(const Duration(seconds: 5), () {
        if (mounted) {
          _showNotification('👁️ 20 saniye uzağa bak! Gözlerini dinlendir.');
          widget.health.lastEyeReminder = now;
          DataManager.saveHealthData(widget.health);
        }
      });
    }
  }

  void _toggleTimer() {
    if (_isRunning) {
      _timer?.cancel();
      setState(() => _isRunning = false);
    } else {
      _playSound(_isWorkMode ? 'basladi.mp3' : 'mola_basladi.mp3');
      setState(() => _isRunning = true);
      _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
        if (_remainingSeconds > 0) {
          setState(() => _remainingSeconds--);
        } else {
          _onTimerComplete();
        }
      });
    }
  }

  Future<void> _playSound(String soundName) async {
    if (!widget.settings.soundEnabled) return;
    try {
      await widget.audioPlayer.setVolume(widget.settings.soundVolume);
      await widget.audioPlayer.play(AssetSource('sounds/$soundName'));
      print(
        '🔊 Ses çalınıyor: $soundName (volume: ${widget.settings.soundVolume})',
      );
    } catch (e) {
      print('❌ Ses çalma hatası: $e');
    }
  }

  void _onTimerComplete() {
    _timer?.cancel();
    setState(() => _isRunning = false);
    if (_isWorkMode) {
      _playSound('bitti.mp3');
      _completePomodoro();
      _sessionCount++;
      setState(() {
        _isWorkMode = false;
        _remainingSeconds =
            (_sessionCount >= 4
                ? widget.settings.longBreakDuration
                : widget.settings.shortBreakDuration) *
            60;
      });
      if (_sessionCount >= 4) _sessionCount = 0;
      _showNotification('🎉 Pomodoro tamamlandı! Mola zamanı!');
      _showBreakActivitySuggestion();

      // Auto-start break özelliği
      if (widget.settings.autoStartBreak) {
        Future.delayed(const Duration(seconds: 2), () {
          if (mounted && !_isRunning) {
            _toggleTimer();
          }
        });
      }
    } else {
      _playSound('mola_bitti.mp3');
      setState(() {
        _isWorkMode = true;
        _remainingSeconds = widget.settings.workDuration * 60;
      });
      _showNotification('💪 Mola bitti! Çalışmaya devam!');
      _checkHealthReminders();
    }
  }

  void _completePomodoro() async {
    final session = PomodoroSession(
      date: DateTime.now(),
      duration: widget.settings.workDuration,
      focusScore: 85 + (DateTime.now().millisecond % 15),
      isWork: true,
    );
    widget.sessions.add(session);
    widget.stats.totalSessions++;
    widget.stats.totalMinutes += widget.settings.workDuration;

    // Günlük istatistikleri güncelle
    await DataManager.updateTodayStats(widget.settings.workDuration, 1);

    _gainXP(50);
    widget.health.currentHealth += 10;
    if (widget.health.currentHealth > widget.health.maxHealth)
      widget.health.currentHealth = widget.health.maxHealth;
    for (var quest in widget.quests) {
      if (!quest.completed) {
        quest.current++;
        if (quest.current >= quest.target) {
          quest.completed = true;
          _gainXP(quest.xpReward);
          _showNotification('✨ Quest tamamlandı: ${quest.title}');
        }
      }
    }
    _checkAchievements();
    widget.onDataChanged();
  }

  void _gainXP(int amount) {
    widget.stats.xp += amount;
    while (widget.stats.xp >= widget.stats.nextLevelXp) {
      widget.stats.xp -= widget.stats.nextLevelXp;
      widget.stats.level++;
      widget.stats.nextLevelXp = (widget.stats.nextLevelXp * 1.5).toInt();
      _showNotification('🎊 Level Up! Şimdi Level ${widget.stats.level}!');
    }
  }

  void _checkAchievements() {
    for (var achievement in widget.achievements) {
      if (!achievement.unlocked) {
        bool unlock = false;
        if (achievement.id == 'first_session' &&
            widget.stats.totalSessions >= 1)
          unlock = true;
        else if (achievement.id == 'streak_7' && widget.stats.streak >= 7)
          unlock = true;
        else if (achievement.id == 'level_5' && widget.stats.level >= 5)
          unlock = true;
        else if (achievement.id == 'total_50' &&
            widget.stats.totalSessions >= 50)
          unlock = true;
        else if (achievement.id == 'total_100' &&
            widget.stats.totalSessions >= 100)
          unlock = true;
        else if (achievement.id == 'level_10' && widget.stats.level >= 10)
          unlock = true;
        if (unlock) {
          achievement.unlocked = true;
          _showNotification('🏆 Başarım: ${achievement.title}');
        }
      }
    }
  }

  void _resetTimer() {
    _timer?.cancel();
    setState(() {
      _isRunning = false;
      _isWorkMode = true;
      _remainingSeconds = widget.settings.workDuration * 60;
    });
  }

  void _showBreakActivitySuggestion() {
    final activities = [
      '🚶 Biraz yürüyüş yap',
      '🧘 Gerinerek kaslarını gevşet',
      '💧 Su iç, hidratasyonunu koru',
      '👁️ Uzağa bakarak gözlerini dinlendir',
      '🪟 Pencereden dışarı bak, yeşil görmeye çalış',
      '🫁 Derin nefes al, rahatlama egzersizi yap',
      '🎵 Favori şarkını dinle',
      '📱 Sevdiklerinle kısa bir sohbet et',
      '☕ Sağlıklı bir atıştırmalık al',
      '🧠 Beyin jimnastiği için basit bir bulmaca çöz',
    ];

    final random = (DateTime.now().millisecond % activities.length);
    final suggestion = activities[random];

    Future.delayed(const Duration(milliseconds: 500), () {
      if (mounted) {
        _showNotification('💡 Mola Önerisi: $suggestion');
      }
    });
  }

  void _showNotification(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        duration: const Duration(seconds: 2),
        behavior: SnackBarBehavior.floating,
      ),
    );
  }

  String _formatTime(int seconds) {
    int minutes = seconds ~/ 60;
    int secs = seconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${secs.toString().padLeft(2, '0')}';
  }

  double _getProgress() {
    int totalSeconds = _isWorkMode
        ? widget.settings.workDuration * 60
        : (_sessionCount >= 4
                  ? widget.settings.longBreakDuration
                  : widget.settings.shortBreakDuration) *
              60;
    return _remainingSeconds / totalSeconds;
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final timerColor = _isWorkMode
        ? theme.colorScheme.primary
        : ThemeColors.getBreakColor();
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              children: [
                _buildLevelSection(theme),
                const SizedBox(height: 16),
                _buildHealthBar(theme),
                const SizedBox(height: 32),
                Text(
                  _isWorkMode ? '🎯 ÇALIŞMA MODU' : '☕ MOLA MODU',
                  style: TextStyle(
                    fontSize: 24,
                    fontWeight: FontWeight.bold,
                    color: timerColor,
                  ),
                ),
                const SizedBox(height: 24),
                SizedBox(
                  width: 280,
                  height: 280,
                  child: Stack(
                    alignment: Alignment.center,
                    children: [
                      SizedBox(
                        width: 280,
                        height: 280,
                        child: CircularProgressIndicator(
                          value: _getProgress(),
                          strokeWidth: 16,
                          backgroundColor: Colors.grey.shade800,
                          valueColor: AlwaysStoppedAnimation<Color>(timerColor),
                        ),
                      ),
                      Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text(
                            _formatTime(_remainingSeconds),
                            style: const TextStyle(
                              fontSize: 56,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            _isRunning ? 'Çalışıyor...' : 'Duraklatıldı',
                            style: TextStyle(
                              fontSize: 16,
                              color: Colors.grey.shade400,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 40),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    ElevatedButton.icon(
                      onPressed: _toggleTimer,
                      icon: Icon(_isRunning ? Icons.pause : Icons.play_arrow),
                      label: Text(_isRunning ? 'Duraklat' : 'Başlat'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: timerColor,
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 32,
                          vertical: 16,
                        ),
                        textStyle: const TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                    const SizedBox(width: 16),
                    ElevatedButton.icon(
                      onPressed: _resetTimer,
                      icon: const Icon(Icons.refresh),
                      label: const Text('Sıfırla'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.grey.shade700,
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 24,
                          vertical: 16,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 32),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    _buildStatCard(
                      '🔥 Streak',
                      '${widget.stats.streak} gün',
                      theme,
                    ),
                    _buildStatCard(
                      '🍅 Toplam',
                      '${widget.stats.totalSessions}',
                      theme,
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildLevelSection(ThemeData theme) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: theme.colorScheme.primary.withOpacity(0.3)),
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Level ${widget.stats.level}',
                style: const TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),
              Text(
                '${widget.stats.xp} / ${widget.stats.nextLevelXp} XP',
                style: TextStyle(fontSize: 16, color: Colors.grey.shade400),
              ),
            ],
          ),
          const SizedBox(height: 8),
          LinearProgressIndicator(
            value: widget.stats.xp / widget.stats.nextLevelXp,
            backgroundColor: Colors.grey.shade800,
            valueColor: AlwaysStoppedAnimation<Color>(
              theme.colorScheme.secondary,
            ),
            minHeight: 12,
            borderRadius: BorderRadius.circular(6),
          ),
        ],
      ),
    );
  }

  Widget _buildHealthBar(ThemeData theme) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.red.withOpacity(0.3)),
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text(
                '❤️ Can',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
              ),
              Text(
                '${widget.health.currentHealth} / ${widget.health.maxHealth}',
                style: TextStyle(fontSize: 16, color: Colors.grey.shade400),
              ),
            ],
          ),
          const SizedBox(height: 8),
          LinearProgressIndicator(
            value: widget.health.currentHealth / widget.health.maxHealth,
            backgroundColor: Colors.grey.shade800,
            valueColor: const AlwaysStoppedAnimation<Color>(Colors.red),
            minHeight: 12,
            borderRadius: BorderRadius.circular(6),
          ),
        ],
      ),
    );
  }

  Widget _buildStatCard(String title, String value, ThemeData theme) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: theme.colorScheme.primary.withOpacity(0.2)),
      ),
      child: Column(
        children: [
          Text(
            title,
            style: TextStyle(fontSize: 14, color: Colors.grey.shade400),
          ),
          const SizedBox(height: 4),
          Text(
            value,
            style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
          ),
        ],
      ),
    );
  }
}
