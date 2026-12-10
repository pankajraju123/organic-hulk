// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'sign_in_response.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$SignInResponseCWProxy {
  SignInResponse accessToken(String accessToken);

  SignInResponse expiresIn(int expiresIn);

  SignInResponse isNewUser(bool isNewUser);

  SignInResponse refreshExpiresIn(int refreshExpiresIn);

  SignInResponse refreshToken(String refreshToken);

  SignInResponse tokenType(SignInResponseTokenTypeEnum tokenType);

  SignInResponse user(UserProfile user);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `SignInResponse(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// SignInResponse(...).copyWith(id: 12, name: "My name")
  /// ````
  SignInResponse call({
    String accessToken,
    int expiresIn,
    bool isNewUser,
    int refreshExpiresIn,
    String refreshToken,
    SignInResponseTokenTypeEnum tokenType,
    UserProfile user,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfSignInResponse.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfSignInResponse.copyWith.fieldName(...)`
class _$SignInResponseCWProxyImpl implements _$SignInResponseCWProxy {
  const _$SignInResponseCWProxyImpl(this._value);

  final SignInResponse _value;

  @override
  SignInResponse accessToken(String accessToken) =>
      this(accessToken: accessToken);

  @override
  SignInResponse expiresIn(int expiresIn) => this(expiresIn: expiresIn);

  @override
  SignInResponse isNewUser(bool isNewUser) => this(isNewUser: isNewUser);

  @override
  SignInResponse refreshExpiresIn(int refreshExpiresIn) =>
      this(refreshExpiresIn: refreshExpiresIn);

  @override
  SignInResponse refreshToken(String refreshToken) =>
      this(refreshToken: refreshToken);

  @override
  SignInResponse tokenType(SignInResponseTokenTypeEnum tokenType) =>
      this(tokenType: tokenType);

  @override
  SignInResponse user(UserProfile user) => this(user: user);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `SignInResponse(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// SignInResponse(...).copyWith(id: 12, name: "My name")
  /// ````
  SignInResponse call({
    Object? accessToken = const $CopyWithPlaceholder(),
    Object? expiresIn = const $CopyWithPlaceholder(),
    Object? isNewUser = const $CopyWithPlaceholder(),
    Object? refreshExpiresIn = const $CopyWithPlaceholder(),
    Object? refreshToken = const $CopyWithPlaceholder(),
    Object? tokenType = const $CopyWithPlaceholder(),
    Object? user = const $CopyWithPlaceholder(),
  }) {
    return SignInResponse(
      accessToken: accessToken == const $CopyWithPlaceholder()
          ? _value.accessToken
          // ignore: cast_nullable_to_non_nullable
          : accessToken as String,
      expiresIn: expiresIn == const $CopyWithPlaceholder()
          ? _value.expiresIn
          // ignore: cast_nullable_to_non_nullable
          : expiresIn as int,
      isNewUser: isNewUser == const $CopyWithPlaceholder()
          ? _value.isNewUser
          // ignore: cast_nullable_to_non_nullable
          : isNewUser as bool,
      refreshExpiresIn: refreshExpiresIn == const $CopyWithPlaceholder()
          ? _value.refreshExpiresIn
          // ignore: cast_nullable_to_non_nullable
          : refreshExpiresIn as int,
      refreshToken: refreshToken == const $CopyWithPlaceholder()
          ? _value.refreshToken
          // ignore: cast_nullable_to_non_nullable
          : refreshToken as String,
      tokenType: tokenType == const $CopyWithPlaceholder()
          ? _value.tokenType
          // ignore: cast_nullable_to_non_nullable
          : tokenType as SignInResponseTokenTypeEnum,
      user: user == const $CopyWithPlaceholder()
          ? _value.user
          // ignore: cast_nullable_to_non_nullable
          : user as UserProfile,
    );
  }
}

extension $SignInResponseCopyWith on SignInResponse {
  /// Returns a callable class that can be used as follows: `instanceOfSignInResponse.copyWith(...)` or like so:`instanceOfSignInResponse.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$SignInResponseCWProxy get copyWith => _$SignInResponseCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

SignInResponse _$SignInResponseFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'SignInResponse',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'access_token',
            'expires_in',
            'is_new_user',
            'refresh_expires_in',
            'refresh_token',
            'token_type',
            'user',
          ],
        );
        final val = SignInResponse(
          accessToken: $checkedConvert('access_token', (v) => v as String),
          expiresIn: $checkedConvert('expires_in', (v) => (v as num).toInt()),
          isNewUser: $checkedConvert('is_new_user', (v) => v as bool),
          refreshExpiresIn: $checkedConvert(
            'refresh_expires_in',
            (v) => (v as num).toInt(),
          ),
          refreshToken: $checkedConvert('refresh_token', (v) => v as String),
          tokenType: $checkedConvert(
            'token_type',
            (v) => $enumDecode(_$SignInResponseTokenTypeEnumEnumMap, v),
          ),
          user: $checkedConvert(
            'user',
            (v) => UserProfile.fromJson(v as Map<String, dynamic>),
          ),
        );
        return val;
      },
      fieldKeyMap: const {
        'accessToken': 'access_token',
        'expiresIn': 'expires_in',
        'isNewUser': 'is_new_user',
        'refreshExpiresIn': 'refresh_expires_in',
        'refreshToken': 'refresh_token',
        'tokenType': 'token_type',
      },
    );

Map<String, dynamic> _$SignInResponseToJson(SignInResponse instance) =>
    <String, dynamic>{
      'access_token': instance.accessToken,
      'expires_in': instance.expiresIn,
      'is_new_user': instance.isNewUser,
      'refresh_expires_in': instance.refreshExpiresIn,
      'refresh_token': instance.refreshToken,
      'token_type': _$SignInResponseTokenTypeEnumEnumMap[instance.tokenType]!,
      'user': instance.user.toJson(),
    };

const _$SignInResponseTokenTypeEnumEnumMap = {
  SignInResponseTokenTypeEnum.bearer: 'bearer',
};
