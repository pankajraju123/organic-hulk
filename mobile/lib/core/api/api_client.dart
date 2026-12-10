import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart' show visibleForTesting;
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:storefront_api/storefront_api.dart';

import '../auth/token_store.dart';
import '../config.dart';

final tokenStoreProvider = Provider<TokenStore>((ref) => TokenStore());

/// Called when the session ends for good (refresh refused): the auth controller signs out.
final sessionExpiredProvider = Provider<StreamController<void>>((ref) {
  final controller = StreamController<void>.broadcast();
  ref.onDispose(controller.close);
  return controller;
});

final apiProvider = Provider<StorefrontApi>((ref) {
  final dio = Dio(
    BaseOptions(
      baseUrl: AppConfig.apiBaseUrl,
      connectTimeout: const Duration(seconds: 8),
      receiveTimeout: const Duration(seconds: 15),
    ),
  );
  dio.interceptors.add(
    AuthInterceptor(
      dio: dio,
      store: ref.watch(tokenStoreProvider),
      onSessionExpired: () => ref.read(sessionExpiredProvider).add(null),
    ),
  );
  return StorefrontApi(dio: dio, interceptors: const []);
});

/// Adds `Authorization: Bearer`, and on `401 token_expired` refreshes **once** and retries
/// (SOT §4 "Mobile"). QueuedInterceptor handles one error at a time, so parallel requests
/// never present the same refresh token twice (reuse would revoke the whole sign-in).
class AuthInterceptor extends QueuedInterceptor {
  AuthInterceptor({required this.dio, required this.store, required this.onSessionExpired});

  final Dio dio;
  final TokenStore store;
  final void Function() onSessionExpired;
  static const _retried = 'auth_retried';

  /// Test hook: the adapter for the plain refresh client (null = default HTTP).
  @visibleForTesting
  static HttpClientAdapter? refreshAdapter;

  @override
  Future<void> onRequest(RequestOptions options, RequestInterceptorHandler handler) async {
    final token = await store.accessToken;
    if (token != null) options.headers['Authorization'] = 'Bearer $token';
    handler.next(options);
  }

  @override
  Future<void> onError(DioException err, ErrorInterceptorHandler handler) async {
    final response = err.response;
    final data = response?.data;
    final code = data is Map && data['error'] is Map ? data['error']['code'] : null;
    final request = err.requestOptions;
    if (response?.statusCode != 401 || code != 'token_expired' || request.extra[_retried] == true) {
      return handler.next(err);
    }
    // Another queued request may already have refreshed: retry with the stored token first.
    final sent = request.headers['Authorization'];
    final current = await store.accessToken;
    if (current != null && sent != 'Bearer $current') {
      return _retry(request, current, handler, err);
    }
    final refresh = await store.refreshToken;
    if (refresh == null) return handler.next(err);
    try {
      final plain = Dio(BaseOptions(baseUrl: dio.options.baseUrl));
      if (refreshAdapter != null) plain.httpClientAdapter = refreshAdapter!;
      final res = await plain.post<Map<String, dynamic>>(
        '/api/v1/auth/refresh',
        data: {'refresh_token': refresh},
      );
      final body = res.data!;
      await store.save(body['access_token'] as String, body['refresh_token'] as String);
      return await _retry(request, body['access_token'] as String, handler, err);
    } on DioException {
      await store.clear(); // any refresh failure ends the session (SOT §4)
      onSessionExpired();
      return handler.next(err);
    }
  }

  Future<void> _retry(
    RequestOptions request,
    String token,
    ErrorInterceptorHandler handler,
    DioException original,
  ) async {
    request.headers['Authorization'] = 'Bearer $token';
    request.extra[_retried] = true;
    try {
      handler.resolve(await dio.fetch<dynamic>(request));
    } on DioException catch (e) {
      handler.next(e);
    }
  }
}
