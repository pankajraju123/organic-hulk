import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:storefront_api/storefront_api.dart';

import '../api/api_client.dart';
import '../api/api_failure.dart';

/// The signed-in user (null when signed out). Email OTP only for now (SOT §4 "Auth").
class AuthController extends AsyncNotifier<UserProfile?> {
  @override
  Future<UserProfile?> build() async {
    final expired = ref.watch(sessionExpiredProvider).stream.listen((_) => state = const AsyncData(null));
    ref.onDispose(expired.cancel);
    if (await ref.read(tokenStoreProvider).accessToken == null &&
        await ref.read(tokenStoreProvider).refreshToken == null) {
      return null;
    }
    try {
      return (await ref.read(apiProvider).getAuthApi().meApiV1MeGet()).data;
    } catch (e) {
      final failure = ApiFailure.from(e);
      if (failure.status == 401 || failure.status == 403) {
        await ref.read(tokenStoreProvider).clear();
        return null;
      }
      rethrow;
    }
  }

  Future<OtpRequested> requestCode(String email) async {
    try {
      final res = await ref
          .read(apiProvider)
          .getAuthApi()
          .requestEmailOtpApiV1AuthOtpEmailRequestPost(emailOtpRequest: EmailOtpRequest(email: email));
      return res.data!;
    } catch (e) {
      throw ApiFailure.from(e);
    }
  }

  Future<void> verifyCode(String email, String code) async {
    try {
      final res = await ref
          .read(apiProvider)
          .getAuthApi()
          .verifyEmailOtpApiV1AuthOtpEmailVerifyPost(
            emailOtpVerify: EmailOtpVerify(email: email, code: code),
          );
      final body = res.data!;
      await ref.read(tokenStoreProvider).save(body.accessToken, body.refreshToken);
      state = AsyncData(body.user);
    } catch (e) {
      throw ApiFailure.from(e);
    }
  }

  Future<void> signOut() async {
    final store = ref.read(tokenStoreProvider);
    final refresh = await store.refreshToken;
    if (refresh != null) {
      unawaited(
        ref
            .read(apiProvider)
            .getAuthApi()
            .logoutApiV1AuthLogoutPost(refreshRequest: RefreshRequest(refreshToken: refresh))
            .then((_) {}, onError: (_) {}),
      );
    }
    await store.clear();
    state = const AsyncData(null);
  }
}

final authProvider = AsyncNotifierProvider<AuthController, UserProfile?>(AuthController.new);
