import 'dart:async';
import 'dart:convert';

import 'package:web_socket_channel/web_socket_channel.dart';

/// Talks to the hub's `smart_hub/*` WebSocket API (local network).
/// The cloud relay will expose the same messages later, so screens only use this class.
class HubClient {
  HubClient(this.baseUri, this.accessToken);

  final Uri baseUri; // e.g. http://192.168.1.10:8123
  final String accessToken;

  WebSocketChannel? _channel;
  int _nextId = 1;
  final _pending = <int, Completer<Map<String, dynamic>>>{};
  final _events = StreamController<Map<String, dynamic>>.broadcast();
  final _authenticated = Completer<void>();

  Stream<Map<String, dynamic>> get stateChanges => _events.stream;

  Future<void> connect() async {
    final wsUri = baseUri.replace(
      scheme: baseUri.scheme == 'https' ? 'wss' : 'ws',
      path: '/api/websocket',
    );
    _channel = WebSocketChannel.connect(wsUri);
    _channel!.stream.listen(_onMessage, onError: _failAll, onDone: () => _failAll('closed'));
    return _authenticated.future.timeout(const Duration(seconds: 10));
  }

  void _onMessage(dynamic raw) {
    final msg = jsonDecode(raw as String) as Map<String, dynamic>;
    switch (msg['type']) {
      case 'auth_required':
        _channel!.sink.add(jsonEncode({'type': 'auth', 'access_token': accessToken}));
      case 'auth_ok':
        _authenticated.complete();
      case 'auth_invalid':
        _authenticated.completeError(StateError('auth_invalid'));
      case 'result':
        final c = _pending.remove(msg['id']);
        if (c == null) return;
        if (msg['success'] == true) {
          c.complete((msg['result'] as Map<String, dynamic>?) ?? {});
        } else {
          c.completeError(HubError.fromJson(msg['error'] as Map<String, dynamic>));
        }
      case 'event':
        _events.add(msg['event'] as Map<String, dynamic>);
    }
  }

  void _failAll(Object error) {
    if (!_authenticated.isCompleted) _authenticated.completeError(error);
    for (final c in _pending.values) {
      c.completeError(error);
    }
    _pending.clear();
  }

  Future<Map<String, dynamic>> _call(String type, [Map<String, dynamic> extra = const {}]) {
    final id = _nextId++;
    final c = Completer<Map<String, dynamic>>();
    _pending[id] = c;
    _channel!.sink.add(jsonEncode({'id': id, 'type': type, ...extra}));
    return c.future;
  }

  Future<Map<String, dynamic>> info() => _call('smart_hub/info');

  Future<List<Map<String, dynamic>>> devices() async =>
      ((await _call('smart_hub/devices'))['devices'] as List).cast<Map<String, dynamic>>();

  Future<void> command(String entityId, String command, [Map<String, dynamic> params = const {}]) =>
      _call('smart_hub/command', {'entity_id': entityId, 'command': command, 'params': params});

  Future<void> subscribe() => _call('smart_hub/subscribe');

  Future<void> close() async {
    await _channel?.sink.close();
    await _events.close();
  }
}

class HubError implements Exception {
  HubError(this.code, this.message);
  factory HubError.fromJson(Map<String, dynamic> j) =>
      HubError(j['code'] as String? ?? 'unknown', j['message'] as String? ?? '');
  final String code;
  final String message;
  @override
  String toString() => 'HubError($code): $message';
}
