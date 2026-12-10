import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:storefront/core/api/api_client.dart';
import 'package:storefront/core/auth/token_store.dart';

/// Fake API: `/me` accepts only "fresh" tokens; `/auth/refresh` rotates (and counts calls).
class FakeApi implements HttpClientAdapter {
  int refreshCalls = 0;
  bool refreshFails = false;

  ResponseBody _json(int status, Object body) => ResponseBody.fromString(
    jsonEncode(body),
    status,
    headers: {Headers.contentTypeHeader: [Headers.jsonContentType]},
  );

  @override
  Future<ResponseBody> fetch(RequestOptions options, Stream<Uint8List>? requestStream, Future<void>? cancelFuture) async {
    if (options.path.endsWith('/auth/refresh')) {
      refreshCalls++;
      await Future<void>.delayed(const Duration(milliseconds: 20));
      if (refreshFails) {
        return _json(401, {'error': {'code': 'refresh_token_reused', 'message': 'x', 'details': [], 'request_id': 'r'}});
      }
      return _json(200, {
        'access_token': 'fresh',
        'refresh_token': 'refresh-2',
        'expires_in': 900,
        'refresh_expires_in': 2592000,
        'token_type': 'bearer',
      });
    }
    if (options.headers['Authorization'] == 'Bearer fresh') return _json(200, {'ok': true});
    return _json(401, {'error': {'code': 'token_expired', 'message': 'expired', 'details': [], 'request_id': 'r'}});
  }

  @override
  void close({bool force = false}) {}
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late FakeApi api;
  late TokenStore store;
  late Dio dio;
  var expired = 0;

  setUp(() async {
    FlutterSecureStorage.setMockInitialValues({});
    store = TokenStore();
    await store.save('stale', 'refresh-1');
    api = FakeApi();
    expired = 0;
    dio = Dio(BaseOptions(baseUrl: 'http://api.test'))..httpClientAdapter = api;
    dio.interceptors.add(AuthInterceptor(dio: dio, store: store, onSessionExpired: () => expired++));
  });

  test('parallel requests with an expired token share one refresh', () async {
    // The refresh request is made by a separate Dio, so route it to the fake too.
    AuthInterceptor.refreshAdapter = api;
    final results = await Future.wait([for (var i = 0; i < 5; i++) dio.get<dynamic>('/api/v1/me')]);
    expect(results.map((r) => r.statusCode), everyElement(200));
    expect(api.refreshCalls, 1); // a reused refresh token would revoke the whole sign-in
    expect(await store.accessToken, 'fresh');
    expect(await store.refreshToken, 'refresh-2');
  });

  test('a refused refresh signs the user out', () async {
    AuthInterceptor.refreshAdapter = api;
    api.refreshFails = true;
    await expectLater(dio.get<dynamic>('/api/v1/me'), throwsA(isA<DioException>()));
    expect(await store.accessToken, isNull);
    expect(expired, 1);
  });
}
