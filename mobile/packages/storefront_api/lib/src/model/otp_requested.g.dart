// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'otp_requested.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$OtpRequestedCWProxy {
  OtpRequested expiresInSeconds(int expiresInSeconds);

  OtpRequested resendAfterSeconds(int resendAfterSeconds);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OtpRequested(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OtpRequested(...).copyWith(id: 12, name: "My name")
  /// ````
  OtpRequested call({int expiresInSeconds, int resendAfterSeconds});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfOtpRequested.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfOtpRequested.copyWith.fieldName(...)`
class _$OtpRequestedCWProxyImpl implements _$OtpRequestedCWProxy {
  const _$OtpRequestedCWProxyImpl(this._value);

  final OtpRequested _value;

  @override
  OtpRequested expiresInSeconds(int expiresInSeconds) =>
      this(expiresInSeconds: expiresInSeconds);

  @override
  OtpRequested resendAfterSeconds(int resendAfterSeconds) =>
      this(resendAfterSeconds: resendAfterSeconds);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OtpRequested(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OtpRequested(...).copyWith(id: 12, name: "My name")
  /// ````
  OtpRequested call({
    Object? expiresInSeconds = const $CopyWithPlaceholder(),
    Object? resendAfterSeconds = const $CopyWithPlaceholder(),
  }) {
    return OtpRequested(
      expiresInSeconds: expiresInSeconds == const $CopyWithPlaceholder()
          ? _value.expiresInSeconds
          // ignore: cast_nullable_to_non_nullable
          : expiresInSeconds as int,
      resendAfterSeconds: resendAfterSeconds == const $CopyWithPlaceholder()
          ? _value.resendAfterSeconds
          // ignore: cast_nullable_to_non_nullable
          : resendAfterSeconds as int,
    );
  }
}

extension $OtpRequestedCopyWith on OtpRequested {
  /// Returns a callable class that can be used as follows: `instanceOfOtpRequested.copyWith(...)` or like so:`instanceOfOtpRequested.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$OtpRequestedCWProxy get copyWith => _$OtpRequestedCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OtpRequested _$OtpRequestedFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'OtpRequested',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const ['expires_in_seconds', 'resend_after_seconds'],
        );
        final val = OtpRequested(
          expiresInSeconds: $checkedConvert(
            'expires_in_seconds',
            (v) => (v as num).toInt(),
          ),
          resendAfterSeconds: $checkedConvert(
            'resend_after_seconds',
            (v) => (v as num).toInt(),
          ),
        );
        return val;
      },
      fieldKeyMap: const {
        'expiresInSeconds': 'expires_in_seconds',
        'resendAfterSeconds': 'resend_after_seconds',
      },
    );

Map<String, dynamic> _$OtpRequestedToJson(OtpRequested instance) =>
    <String, dynamic>{
      'expires_in_seconds': instance.expiresInSeconds,
      'resend_after_seconds': instance.resendAfterSeconds,
    };
