// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'email_otp_request.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$EmailOtpRequestCWProxy {
  EmailOtpRequest email(String email);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `EmailOtpRequest(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// EmailOtpRequest(...).copyWith(id: 12, name: "My name")
  /// ````
  EmailOtpRequest call({String email});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfEmailOtpRequest.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfEmailOtpRequest.copyWith.fieldName(...)`
class _$EmailOtpRequestCWProxyImpl implements _$EmailOtpRequestCWProxy {
  const _$EmailOtpRequestCWProxyImpl(this._value);

  final EmailOtpRequest _value;

  @override
  EmailOtpRequest email(String email) => this(email: email);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `EmailOtpRequest(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// EmailOtpRequest(...).copyWith(id: 12, name: "My name")
  /// ````
  EmailOtpRequest call({Object? email = const $CopyWithPlaceholder()}) {
    return EmailOtpRequest(
      email: email == const $CopyWithPlaceholder()
          ? _value.email
          // ignore: cast_nullable_to_non_nullable
          : email as String,
    );
  }
}

extension $EmailOtpRequestCopyWith on EmailOtpRequest {
  /// Returns a callable class that can be used as follows: `instanceOfEmailOtpRequest.copyWith(...)` or like so:`instanceOfEmailOtpRequest.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$EmailOtpRequestCWProxy get copyWith => _$EmailOtpRequestCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

EmailOtpRequest _$EmailOtpRequestFromJson(Map<String, dynamic> json) =>
    $checkedCreate('EmailOtpRequest', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['email']);
      final val = EmailOtpRequest(
        email: $checkedConvert('email', (v) => v as String),
      );
      return val;
    });

Map<String, dynamic> _$EmailOtpRequestToJson(EmailOtpRequest instance) =>
    <String, dynamic>{'email': instance.email};
