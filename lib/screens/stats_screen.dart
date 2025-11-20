import 'package:flutter/material.dart';
import '../models/user_data.dart';
import '../services/data_manager.dart';

class StatsScreen extends StatefulWidget {
  final UserStats stats;
  final List<PomodoroSession> sessions;
  final AppSettings settings;

  const StatsScreen({
    super.key,
    required this.stats,
    required this.sessions,
    required this.settings,
  });

  @override
  State<StatsScreen> createState() => _StatsScreenState();
}

class _StatsScreenState extends State<StatsScreen> {
  DailyStats? _todayStats;
  Map<String, int>? _weekStats;
  Map<String, int>? _monthStats;

  @override
  void initState() {
    super.initState();
    _loadStats();
  }

  Future<void> _loadStats() async {
    final today = await DataManager.getTodayStats();
    final week = await DataManager.getWeekStats();
    final month = await DataManager.getMonthStats();
    setState(() {
      _todayStats = today;
      _weekStats = week;
      _monthStats = month;
    });
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final today = DateTime.now();
    final todaySessions = widget.sessions
        .where(
          (s) =>
              s.date.year == today.year &&
              s.date.month == today.month &&
              s.date.day == today.day,
        )
        .length;
    final weekStart = today.subtract(Duration(days: today.weekday - 1));
    final weekSessions = widget.sessions
        .where((s) => s.date.isAfter(weekStart))
        .length;
    final avgFocus = widget.sessions.isEmpty
        ? 0.0
        : widget.sessions.map((s) => s.focusScore).reduce((a, b) => a + b) /
              widget.sessions.length;

    return Scaffold(
      appBar: AppBar(title: const Text('📊 İstatistikler'), centerTitle: true),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _buildLevelCard(theme),
              const SizedBox(height: 16),
              // Günlük Hedef Kartı
              if (_todayStats != null) _buildDailyGoalCard(theme),
              const SizedBox(height: 16),
              GridView.count(
                crossAxisCount: 2,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                mainAxisSpacing: 12,
                crossAxisSpacing: 12,
                childAspectRatio: 1.5,
                children: [
                  _buildStatCard(
                    '🍅 Toplam Pomodoro',
                    '${widget.stats.totalSessions}',
                    theme,
                  ),
                  _buildStatCard(
                    '⏱️ Toplam Dakika',
                    '${widget.stats.totalMinutes}',
                    theme,
                  ),
                  _buildStatCard(
                    '🔥 Streak',
                    '${widget.stats.streak} gün',
                    theme,
                  ),
                  _buildStatCard(
                    '🏆 Max Streak',
                    '${widget.stats.maxStreak} gün',
                    theme,
                  ),
                  _buildStatCard('📅 Bugün', '$todaySessions oturum', theme),
                  _buildStatCard('📆 Bu Hafta', '$weekSessions oturum', theme),
                ],
              ),
              const SizedBox(height: 16),
              // Haftalık ve Aylık İstatistikler
              if (_weekStats != null && _monthStats != null) ...[
                Row(
                  children: [
                    Expanded(
                      child: _buildStatCard(
                        '📅 7 Gün',
                        '${_weekStats!['pomodoros']} 🍅\n${_weekStats!['minutes']} dk',
                        theme,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _buildStatCard(
                        '📆 30 Gün',
                        '${_monthStats!['pomodoros']} 🍅\n${_monthStats!['minutes']} dk',
                        theme,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
              ],
              _buildStatCard(
                '🎯 Ortalama Odaklanma',
                '${avgFocus.toStringAsFixed(1)}%',
                theme,
              ),
              const SizedBox(height: 24),
              Text(
                '📜 Son Seanslar',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 12),
              _buildSessionsList(theme),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildLevelCard(ThemeData theme) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [theme.colorScheme.primary, theme.colorScheme.secondary],
        ),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Level ${widget.stats.level}',
                style: const TextStyle(
                  fontSize: 32,
                  fontWeight: FontWeight.bold,
                  color: Colors.white,
                ),
              ),
              Text(
                '${widget.stats.xp} / ${widget.stats.nextLevelXp} XP',
                style: const TextStyle(fontSize: 16, color: Colors.white70),
              ),
            ],
          ),
          const SizedBox(height: 12),
          LinearProgressIndicator(
            value: widget.stats.xp / widget.stats.nextLevelXp,
            backgroundColor: Colors.white24,
            valueColor: const AlwaysStoppedAnimation<Color>(Colors.white),
            minHeight: 10,
            borderRadius: BorderRadius.circular(5),
          ),
        ],
      ),
    );
  }

  Widget _buildDailyGoalCard(ThemeData theme) {
    final minuteProgress =
        (_todayStats!.minutes / widget.settings.dailyGoalMinutes).clamp(
          0.0,
          1.0,
        );
    final pomodoroProgress =
        (_todayStats!.pomodoros / widget.settings.dailyGoalPomodoros).clamp(
          0.0,
          1.0,
        );

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: theme.colorScheme.secondary.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            '🎯 Günlük Hedefler',
            style: theme.textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        const Text('⏱️ Dakika', style: TextStyle(fontSize: 14)),
                        Text(
                          '${_todayStats!.minutes}/${widget.settings.dailyGoalMinutes}',
                          style: TextStyle(
                            color: theme.colorScheme.primary,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    LinearProgressIndicator(
                      value: minuteProgress,
                      backgroundColor: Colors.grey.shade800,
                      valueColor: AlwaysStoppedAnimation<Color>(
                        theme.colorScheme.primary,
                      ),
                      minHeight: 8,
                      borderRadius: BorderRadius.circular(4),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        const Text(
                          '🍅 Pomodoro',
                          style: TextStyle(fontSize: 14),
                        ),
                        Text(
                          '${_todayStats!.pomodoros}/${widget.settings.dailyGoalPomodoros}',
                          style: TextStyle(
                            color: theme.colorScheme.secondary,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    LinearProgressIndicator(
                      value: pomodoroProgress,
                      backgroundColor: Colors.grey.shade800,
                      valueColor: AlwaysStoppedAnimation<Color>(
                        theme.colorScheme.secondary,
                      ),
                      minHeight: 8,
                      borderRadius: BorderRadius.circular(4),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatCard(String title, String value, ThemeData theme) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: theme.colorScheme.primary.withOpacity(0.3)),
      ),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Text(
            title,
            style: TextStyle(fontSize: 12, color: Colors.grey.shade400),
            textAlign: TextAlign.center,
            maxLines: 2,
          ),
          const SizedBox(height: 8),
          Text(
            value,
            style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  Widget _buildSessionsList(ThemeData theme) {
    final recentSessions = widget.sessions.reversed.take(10).toList();
    if (recentSessions.isEmpty) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Text(
            'Henüz seans kaydı yok',
            style: TextStyle(color: Colors.grey.shade600),
          ),
        ),
      );
    }
    return ListView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: recentSessions.length,
      itemBuilder: (context, index) {
        final session = recentSessions[index];
        return Card(
          margin: const EdgeInsets.only(bottom: 8),
          child: ListTile(
            leading: CircleAvatar(
              backgroundColor: theme.colorScheme.primary,
              child: const Icon(Icons.timer, color: Colors.white),
            ),
            title: Text(
              '${session.duration} dakika ${session.isWork ? 'Çalışma' : 'Mola'}',
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            subtitle: Text(
              '${session.date.day}/${session.date.month}/${session.date.year} - ${session.date.hour}:${session.date.minute.toString().padLeft(2, '0')}',
            ),
            trailing: Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              decoration: BoxDecoration(
                color: theme.colorScheme.secondary.withOpacity(0.2),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                '${session.focusScore}%',
                style: TextStyle(
                  color: theme.colorScheme.secondary,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ),
        );
      },
    );
  }
}
