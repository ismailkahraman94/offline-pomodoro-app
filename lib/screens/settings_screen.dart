import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../models/user_data.dart';
import '../services/data_manager.dart';

class SettingsScreen extends StatefulWidget {
  final AppSettings settings;
  final VoidCallback onThemeChanged;
  final VoidCallback onDataChanged;

  const SettingsScreen({
    super.key,
    required this.settings,
    required this.onThemeChanged,
    required this.onDataChanged,
  });

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  @override
  void initState() {
    super.initState();
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        duration: const Duration(seconds: 3),
        behavior: SnackBarBehavior.floating,
      ),
    );
  }

  Future<void> _exportCSV() async {
    try {
      final sessions = await DataManager.loadSessions();
      final csv = DataManager.exportSessionsToCSV(sessions);

      // Kopyala ve bildir
      // ignore: deprecated_member_use
      await Clipboard.setData(ClipboardData(text: csv));
      _showMessage('✅ CSV verisi kopyalandı! Dosyaya yapıştırabilirsiniz.');
    } catch (e) {
      _showMessage('❌ CSV export hatası: $e');
    }
  }

  Future<void> _createBackup() async {
    try {
      final backup = await DataManager.createBackup();
      final json = jsonEncode(backup);

      // ignore: deprecated_member_use
      await Clipboard.setData(ClipboardData(text: json));
      _showMessage('✅ Backup JSON kopyalandı! Güvenli bir yere kaydedin.');
    } catch (e) {
      _showMessage('❌ Backup hatası: $e');
    }
  }

  Future<void> _restoreBackup() async {
    // Kullanıcıdan JSON al
    showDialog(
      context: context,
      builder: (context) {
        final controller = TextEditingController();
        return AlertDialog(
          title: const Text('📥 Backup Geri Yükle'),
          content: TextField(
            controller: controller,
            decoration: const InputDecoration(
              labelText: 'Backup JSON\'ını buraya yapıştırın',
              border: OutlineInputBorder(),
            ),
            maxLines: 10,
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text('İptal'),
            ),
            TextButton(
              onPressed: () async {
                try {
                  final json = jsonDecode(controller.text);
                  final success = await DataManager.restoreBackup(json);
                  Navigator.pop(context);
                  if (success) {
                    _showMessage('✅ Backup başarıyla geri yüklendi!');
                    widget.onDataChanged();
                  } else {
                    _showMessage('❌ Backup geri yükleme başarısız!');
                  }
                } catch (e) {
                  Navigator.pop(context);
                  _showMessage('❌ Geçersiz JSON formatı: $e');
                }
              },
              child: const Text('Geri Yükle'),
            ),
          ],
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(title: const Text('⚙️ Ayarlar'), centerTitle: true),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '🔄 Çalışma Döngüsü Preset',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              _buildCyclePresets(theme),
              const SizedBox(height: 24),
              Text(
                '⏱️ Süre Ayarları',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              _buildSlider(
                '🎯 Çalışma Süresi',
                widget.settings.workDuration,
                1,
                60,
                (value) {
                  setState(() => widget.settings.workDuration = value.toInt());
                  DataManager.saveSettings(widget.settings);
                },
                '${widget.settings.workDuration} dakika',
                theme,
              ),
              const SizedBox(height: 12),
              _buildSlider(
                '☕ Kısa Mola',
                widget.settings.shortBreakDuration,
                1,
                30,
                (value) {
                  setState(
                    () => widget.settings.shortBreakDuration = value.toInt(),
                  );
                  DataManager.saveSettings(widget.settings);
                },
                '${widget.settings.shortBreakDuration} dakika',
                theme,
              ),
              const SizedBox(height: 12),
              _buildSlider(
                '🌟 Uzun Mola',
                widget.settings.longBreakDuration,
                5,
                60,
                (value) {
                  setState(
                    () => widget.settings.longBreakDuration = value.toInt(),
                  );
                  DataManager.saveSettings(widget.settings);
                },
                '${widget.settings.longBreakDuration} dakika',
                theme,
              ),
              const SizedBox(height: 24),
              Text(
                '� Günlük Hedefler',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              _buildSlider(
                '⏱️ Hedef Dakika',
                widget.settings.dailyGoalMinutes,
                30,
                480,
                (value) {
                  setState(
                    () => widget.settings.dailyGoalMinutes = value.toInt(),
                  );
                  DataManager.saveSettings(widget.settings);
                },
                '${widget.settings.dailyGoalMinutes} dakika',
                theme,
              ),
              const SizedBox(height: 12),
              _buildSlider(
                '🍅 Hedef Pomodoro',
                widget.settings.dailyGoalPomodoros,
                1,
                20,
                (value) {
                  setState(
                    () => widget.settings.dailyGoalPomodoros = value.toInt(),
                  );
                  DataManager.saveSettings(widget.settings);
                },
                '${widget.settings.dailyGoalPomodoros} pomodoro',
                theme,
              ),
              const SizedBox(height: 24),
              Text(
                '�🎨 Tema Rengi',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              _buildThemeSelector(theme),
              const SizedBox(height: 24),
              Text(
                '🔔 Ses & Bildirimler',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 12),
              SwitchListTile(
                title: const Text('🔊 Ses Efektleri'),
                value: widget.settings.soundEnabled,
                onChanged: (value) {
                  setState(() => widget.settings.soundEnabled = value);
                  DataManager.saveSettings(widget.settings);
                },
                tileColor: theme.colorScheme.surface,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
              const SizedBox(height: 8),
              if (widget.settings.soundEnabled) ...[
                _buildSlider(
                  '🔊 Ses Seviyesi',
                  (widget.settings.soundVolume * 100).toInt(),
                  0,
                  100,
                  (value) {
                    setState(() => widget.settings.soundVolume = value / 100);
                    DataManager.saveSettings(widget.settings);
                  },
                  '${(widget.settings.soundVolume * 100).toInt()}%',
                  theme,
                ),
                const SizedBox(height: 8),
                SwitchListTile(
                  title: const Text('⏱️ Tik Sesi (Her Saniye)'),
                  subtitle: const Text('Timer çalışırken tik sesi çalar'),
                  value: widget.settings.tickSoundEnabled,
                  onChanged: (value) {
                    setState(() => widget.settings.tickSoundEnabled = value);
                    DataManager.saveSettings(widget.settings);
                  },
                  tileColor: theme.colorScheme.surface,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
                const SizedBox(height: 8),
              ],
              SwitchListTile(
                title: const Text('🔔 Bildirimler'),
                value: widget.settings.notificationsEnabled,
                onChanged: (value) {
                  setState(() => widget.settings.notificationsEnabled = value);
                  DataManager.saveSettings(widget.settings);
                },
                tileColor: theme.colorScheme.surface,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
              const SizedBox(height: 8),
              SwitchListTile(
                title: const Text('▶️ Molayı Otomatik Başlat'),
                subtitle: const Text(
                  'Pomodoro bittiğinde mola otomatik başlar',
                ),
                value: widget.settings.autoStartBreak,
                onChanged: (value) {
                  setState(() => widget.settings.autoStartBreak = value);
                  DataManager.saveSettings(widget.settings);
                },
                tileColor: theme.colorScheme.surface,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
              const SizedBox(height: 24),
              Text(
                '📊 Veri Yönetimi',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              Row(
                children: [
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: _exportCSV,
                      icon: const Icon(Icons.table_chart),
                      label: const Text('CSV\nExport'),
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        backgroundColor: theme.colorScheme.primary,
                        foregroundColor: Colors.white,
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: _createBackup,
                      icon: const Icon(Icons.backup),
                      label: const Text('Backup\nYap'),
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        backgroundColor: theme.colorScheme.secondary,
                        foregroundColor: Colors.white,
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: _restoreBackup,
                      icon: const Icon(Icons.restore),
                      label: const Text('Geri\nYükle'),
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        backgroundColor: Colors.orange.shade700,
                        foregroundColor: Colors.white,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 24),
              Text(
                '🗑️ Tehlikeli Alan',
                style: theme.textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              ElevatedButton.icon(
                onPressed: () async {
                  final confirm = await showDialog<bool>(
                    context: context,
                    builder: (context) => AlertDialog(
                      title: const Text('⚠️ Emin misiniz?'),
                      content: const Text(
                        'Tüm verileriniz silinecek ve bu işlem geri alınamaz!',
                      ),
                      actions: [
                        TextButton(
                          onPressed: () => Navigator.pop(context, false),
                          child: const Text('İptal'),
                        ),
                        TextButton(
                          onPressed: () => Navigator.pop(context, true),
                          child: const Text(
                            'Sil',
                            style: TextStyle(color: Colors.red),
                          ),
                        ),
                      ],
                    ),
                  );
                  if (confirm == true) {
                    await DataManager.saveUserStats(UserStats());
                    await DataManager.saveHealthData(HealthData());
                    await DataManager.saveQuests([]);
                    await DataManager.saveSessions([]);
                    await DataManager.saveAchievements([]);
                    widget.onDataChanged();
                    _showMessage('✅ Tüm veriler sıfırlandı!');
                  }
                },
                icon: const Icon(Icons.delete_forever),
                label: const Text('Tüm Verileri Sıfırla'),
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  backgroundColor: Colors.red.shade800,
                  foregroundColor: Colors.white,
                  minimumSize: const Size(double.infinity, 0),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSlider(
    String label,
    int value,
    int min,
    int max,
    Function(double) onChanged,
    String displayValue,
    ThemeData theme,
  ) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                label,
                style: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.bold,
                ),
              ),
              Text(
                displayValue,
                style: TextStyle(
                  color: theme.colorScheme.primary,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          Slider(
            value: value.toDouble(),
            min: min.toDouble(),
            max: max.toDouble(),
            divisions: max - min,
            onChanged: onChanged,
          ),
        ],
      ),
    );
  }

  Widget _buildCyclePresets(ThemeData theme) {
    final presets = CyclePreset.getPresets();
    return Column(
      children: presets.map((preset) {
        return Card(
          margin: const EdgeInsets.only(bottom: 12),
          child: ListTile(
            leading: Text(
              preset.name.split(' ')[0],
              style: const TextStyle(fontSize: 24),
            ),
            title: Text(
              preset.name.substring(2),
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            subtitle: Text(
              preset.description,
              style: TextStyle(fontSize: 12, color: Colors.grey.shade400),
            ),
            trailing: ElevatedButton(
              onPressed: () {
                // İlk 3 değeri (work, short break, long break) al
                if (preset.cycle.length >= 3) {
                  setState(() {
                    widget.settings.workDuration = preset.cycle[0];
                    widget.settings.shortBreakDuration = preset.cycle[1];
                    widget.settings.longBreakDuration = preset.cycle.length >= 8
                        ? preset.cycle[7]
                        : preset.cycle[preset.cycle.length - 1];
                  });
                  DataManager.saveSettings(widget.settings);
                  _showMessage('✅ ${preset.name} preset\'i uygulandı!');
                }
              },
              child: const Text('Uygula'),
            ),
          ),
        );
      }).toList(),
    );
  }

  Widget _buildThemeSelector(ThemeData theme) {
    final themes = ['red', 'blue', 'green', 'purple'];
    final themeIcons = {
      'red': '🔴',
      'blue': '🔵',
      'green': '🟢',
      'purple': '🟣',
    };
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 4,
        mainAxisSpacing: 12,
        crossAxisSpacing: 12,
      ),
      itemCount: themes.length,
      itemBuilder: (context, index) {
        final themeName = themes[index];
        final isSelected = widget.settings.theme == themeName;
        return GestureDetector(
          onTap: () {
            setState(() => widget.settings.theme = themeName);
            DataManager.saveSettings(widget.settings);
            widget.onThemeChanged();
          },
          child: Container(
            decoration: BoxDecoration(
              color: theme.colorScheme.surface,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: isSelected
                    ? theme.colorScheme.primary
                    : Colors.transparent,
                width: 3,
              ),
            ),
            child: Center(
              child: Text(
                themeIcons[themeName]!,
                style: const TextStyle(fontSize: 32),
              ),
            ),
          ),
        );
      },
    );
  }
}
