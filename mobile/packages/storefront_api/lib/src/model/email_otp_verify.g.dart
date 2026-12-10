// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'email_otp_verify.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$EmailOtpVerifyCWProxy {
  EmailOtpVerify code(String code);

  EmailOtpVerify email(String email);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `EmailOtpVerify(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// EmailOtpVerify(...).copyWith(id: 12, name: "My name")
  /// ````
  EmailOtpVerify call({String code, String email});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfEmailOtpVerify.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfEmailOtpVerify.copyWith.fieldName(...)`
class _$EmailOtpVerifyCWProxyImpl implements _$EmailOtpVerifyCWProxy {
  const _$EmailOtpVerifyCWProxyImpl(this._value);

  final EmailOtpVerify _value;

  @override
  EmailOtpVerify code(String code) => this(code: code);

  @override
  EmailOtpVerify email(String email) => this(email: email);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `EmailOtpVerify(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// EmailOtpVerify(...).copyWith(id: 12, name: "My name")
  /// ````
  EmailOtpVerify call({
    Object? code = const $CopyWithPlaceholder(),
    Object? email = const $CopyWithPlaceholder(),
  }) {
    return EmailOtpVerify(
      code: code == const $CopyWithPlaceholder()
          ? _value.code
          // ignore: cast_nullable_to_non_nullable
          : code as String,
      email: email == const $CopyWithPlaceholder()
          ? _value.email
          // ignore: cast_nullable_to_non_nullable
          : email as String,
    );
  }
}

extension $EmailOtpVerifyCopyWith on EmailOtpVerify {
  /// Returns a callable class that can be used as follows: `instanceOfEmailOtpVerify.copyWith(...)` or like so:`instanceOfEmailOtpVerify.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$EmailOtpVerifyCWProxy get copyWith => _$EmailOtpVerifyCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

EmailOtpVerify _$EmailOtpVerifyFromJson(Map<String, dynamic> json) =>
    $checkedCreate('EmailOtpVerify', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['code', 'email']);
      final val = EmailOtpVerify(
        code: $checkedConvert('code', (v) => v as String),
        email: $checkedConvert('email', (v) => v as String),
      );
      return val;
    });

Map<String, dynamic> _$EmailOtpVerifyToJson(EmailOtpVerify instance) =>
    <String, dynamic>{'code': instance.code, 'email': instance.email};
