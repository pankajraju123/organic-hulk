// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'error_detail.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ErrorDetailCWProxy {
  ErrorDetail field(String? field);

  ErrorDetail issue(String issue);

  ErrorDetail meta(Map<String, Object>? meta);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ErrorDetail(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ErrorDetail(...).copyWith(id: 12, name: "My name")
  /// ````
  ErrorDetail call({String? field, String issue, Map<String, Object>? meta});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfErrorDetail.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfErrorDetail.copyWith.fieldName(...)`
class _$ErrorDetailCWProxyImpl implements _$ErrorDetailCWProxy {
  const _$ErrorDetailCWProxyImpl(this._value);

  final ErrorDetail _value;

  @override
  ErrorDetail field(String? field) => this(field: field);

  @override
  ErrorDetail issue(String issue) => this(issue: issue);

  @override
  ErrorDetail meta(Map<String, Object>? meta) => this(meta: meta);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ErrorDetail(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ErrorDetail(...).copyWith(id: 12, name: "My name")
  /// ````
  ErrorDetail call({
    Object? field = const $CopyWithPlaceholder(),
    Object? issue = const $CopyWithPlaceholder(),
    Object? meta = const $CopyWithPlaceholder(),
  }) {
    return ErrorDetail(
      field: field == const $CopyWithPlaceholder()
          ? _value.field
          // ignore: cast_nullable_to_non_nullable
          : field as String?,
      issue: issue == const $CopyWithPlaceholder()
          ? _value.issue
          // ignore: cast_nullable_to_non_nullable
          : issue as String,
      meta: meta == const $CopyWithPlaceholder()
          ? _value.meta
          // ignore: cast_nullable_to_non_nullable
          : meta as Map<String, Object>?,
    );
  }
}

extension $ErrorDetailCopyWith on ErrorDetail {
  /// Returns a callable class that can be used as follows: `instanceOfErrorDetail.copyWith(...)` or like so:`instanceOfErrorDetail.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ErrorDetailCWProxy get copyWith => _$ErrorDetailCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ErrorDetail _$ErrorDetailFromJson(Map<String, dynamic> json) =>
    $checkedCreate('ErrorDetail', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['issue']);
      final val = ErrorDetail(
        field: $checkedConvert('field', (v) => v as String?),
        issue: $checkedConvert('issue', (v) => v as String),
        meta: $checkedConvert(
          'meta',
          (v) => (v as Map<String, dynamic>?)?.map(
            (k, e) => MapEntry(k, e as Object),
          ),
        ),
      );
      return val;
    });

Map<String, dynamic> _$ErrorDetailToJson(ErrorDetail instance) =>
    <String, dynamic>{
      'field': ?instance.field,
      'issue': instance.issue,
      'meta': ?instance.meta,
    };
