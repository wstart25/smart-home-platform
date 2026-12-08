import 'dart:async';

import 'package:flutter/material.dart';

import '../hub/hub_client.dart';
import '../l10n/app_localizations.dart';

class DevicesScreen extends StatefulWidget {
  const DevicesScreen({super.key, required this.client});
  final HubClient client;

  @override
  State<DevicesScreen> createState() => _DevicesScreenState();
}

class _DevicesScreenState extends State<DevicesScreen> {
  List<Map<String, dynamic>> _devices = [];
  final Map<String, String> _states = {};
  StreamSubscription<Map<String, dynamic>>? _sub;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final devices = await widget.client.devices();
    _sub ??= widget.client.stateChanges.listen((e) {
      setState(() => _states[e['entity_id'] as String] = e['state'] as String? ?? 'unavailable');
    });
    await widget.client.subscribe();
    setState(() {
      _devices = devices;
      for (final d in devices) {
        for (final e in (d['entities'] as List).cast<Map<String, dynamic>>()) {
          _states[e['entity_id'] as String] = e['state'] as String;
        }
      }
    });
  }

  @override
  void dispose() {
    _sub?.cancel();
    widget.client.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final t = AppLocalizations.of(context)!;
    return Scaffold(
      appBar: AppBar(title: Text('${t.devices} · ${t.deviceCount(_devices.length)}')),
      body: _devices.isEmpty
          ? Center(child: Text(t.noDevices))
          : RefreshIndicator(
              onRefresh: _load,
              child: ListView(
                children: [for (final d in _devices) _deviceTile(context, t, d)],
              ),
            ),
    );
  }

  Widget _deviceTile(BuildContext context, AppLocalizations t, Map<String, dynamic> d) {
    final entities = (d['entities'] as List).cast<Map<String, dynamic>>();
    final toggle = entities.where((e) => ['switch', 'light', 'fan'].contains(e['capability'])).firstOrNull;
    final room = (d['room'] as Map<String, dynamic>?)?['name'] as String? ?? t.noRoom;
    final subtitle = '$room · ${d['brand']}';
    if (toggle == null) {
      return ListTile(title: Text(d['name'] as String), subtitle: Text(subtitle));
    }
    final id = toggle['entity_id'] as String;
    final state = _states[id] ?? 'unavailable';
    return SwitchListTile(
      title: Text(d['name'] as String),
      subtitle: Text(state == 'unavailable' ? '$subtitle · ${t.offline}' : subtitle),
      value: state == 'on',
      onChanged: state == 'unavailable'
          ? null
          : (v) => widget.client.command(id, v ? 'turn_on' : 'turn_off'),
    );
  }
}
