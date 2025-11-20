import 'package:flutter/material.dart';
import 'package:audioplayers/audioplayers.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:async';
import 'models/user_data.dart';
import 'services/data_manager.dart';
import 'utils/theme_colors.dart';
import 'screens/home_screen.dart';
import 'screens/stats_screen.dart';
import 'screens/quests_screen.dart';
import 'screens/settings_screen.dart';

void main() {
  runApp(const PomodoroApp());
}

class PomodoroApp extends StatefulWidget {
  const PomodoroApp({super.key});

  @override
  State<PomodoroApp> createState() => _PomodoroAppState();
}

class _PomodoroAppState extends State<PomodoroApp> {
  String _currentTheme = 'red';

  @override
  void initState() {
    super.initState();
    _loadTheme();
  }

  Future<void> _loadTheme() async {
    final settings = await DataManager.loadSettings();
    setState(() => _currentTheme = settings.theme);
  }

  void _updateTheme() async {
    final settings = await DataManager.loadSettings();
    setState(() => _currentTheme = settings.theme);
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Pomodoro Timer',
      debugShowCheckedModeBanner: false,
      theme: ThemeColors.getTheme(_currentTheme),
      home: MainNavigator(onThemeChanged: _updateTheme),
    );
  }
}

class MainNavigator extends StatefulWidget {
  final VoidCallback onThemeChanged;
  const MainNavigator({super.key, required this.onThemeChanged});

  @override
  State<MainNavigator> createState() => _MainNavigatorState();
}

class _MainNavigatorState extends State<MainNavigator> {
  int _currentIndex = 0;
  late UserStats _stats;
  late HealthData _health;
  late List<Quest> _quests;
  late List<PomodoroSession> _sessions;
  late List<Achievement> _achievements;
  late List<DailyStats> _dailyStats;
  late AppSettings _settings;
  final AudioPlayer _audioPlayer = AudioPlayer();
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadAllData();
  }

  @override
  void dispose() {
    super.dispose();
  }

  Future<void> _loadAllData() async {
    _stats = await DataManager.loadUserStats();
    _health = await DataManager.loadHealthData();
    _quests = await DataManager.loadQuests();
    _sessions = await DataManager.loadSessions();
    _achievements = await DataManager.loadAchievements();
    _dailyStats = await DataManager.loadDailyStats();
    _settings = await DataManager.loadSettings();
    _checkDailyReset();
    setState(() => _isLoading = false);
  }

  void _checkDailyReset() {
    final now = DateTime.now();
    final lastSession = _sessions.isEmpty ? null : _sessions.last.date;
    if (lastSession != null) {
      final daysDiff = now.difference(lastSession).inDays;
      if (daysDiff >= 1) {
        if (daysDiff == 1) {
          _stats.streak++;
          if (_stats.streak > _stats.maxStreak)
            _stats.maxStreak = _stats.streak;
        } else {
          _stats.streak = 0;
        }
      }
    }
    DataManager.saveUserStats(_stats);
  }

  Future<void> _refreshData() async {
    // Verileri kaydet
    await DataManager.saveUserStats(_stats);
    await DataManager.saveHealthData(_health);
    await DataManager.saveQuests(_quests);
    await DataManager.saveSessions(_sessions);
    await DataManager.saveAchievements(_achievements);
    await DataManager.saveDailyStats(_dailyStats);
    await DataManager.saveSettings(_settings);
    setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    final screens = [
      HomeScreen(
        stats: _stats,
        health: _health,
        quests: _quests,
        sessions: _sessions,
        achievements: _achievements,
        settings: _settings,
        audioPlayer: _audioPlayer,
        onDataChanged: _refreshData,
      ),
      StatsScreen(stats: _stats, sessions: _sessions, settings: _settings),
      QuestsScreen(quests: _quests, achievements: _achievements),
      SettingsScreen(
        settings: _settings,
        onThemeChanged: widget.onThemeChanged,
        onDataChanged: _refreshData,
      ),
    ];

    return Scaffold(
      body: screens[_currentIndex],
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        onTap: (index) => setState(() => _currentIndex = index),
        type: BottomNavigationBarType.fixed,
        selectedItemColor: Theme.of(context).colorScheme.primary,
        unselectedItemColor: Colors.grey,
        items: const [
          BottomNavigationBarItem(
            icon: Icon(Icons.timer),
            label: 'Zamanlayıcı',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.bar_chart),
            label: 'İstatistikler',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.task_alt),
            label: 'Görevler',
          ),
          BottomNavigationBarItem(icon: Icon(Icons.settings), label: 'Ayarlar'),
        ],
      ),
    );
  }
}
