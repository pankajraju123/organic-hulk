// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'spec_in.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$SpecInCWProxy {
  SpecIn label(String label);

  SpecIn value(String value);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `SpecIn(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// SpecIn(...).copyWith(id: 12, name: "My name")
  /// ````
  SpecIn call({String label, String value});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfSpecIn.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfSpecIn.copyWith.fieldName(...)`
class _$SpecInCWProxyImpl implements _$SpecInCWProxy {
  const _$SpecInCWProxyImpl(this._value);

  final SpecIn _value;

  @override
  SpecIn label(String label) => this(label: label);

  @override
  SpecIn value(String value) => this(value: value);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `SpecIn(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// SpecIn(...).copyWith(id: 12, name: "My name")
  /// ````
  SpecIn call({
    Object? label = const $CopyWithPlaceholder(),
    Object? value = const $CopyWithPlaceholder(),
  }) {
    return SpecIn(
      label: label == const $CopyWithPlaceholder()
          ? _value.label
          // ignore: cast_nullable_to_non_nullable
          : label as String,
      value: value == const $CopyWithPlaceholder()
          ? _value.value
          // ignore: cast_nullable_to_non_nullable
          : value as String,
    );
  }
}

extension $SpecInCopyWith on SpecIn {
  /// Returns a callable class that can be used as follows: `instanceOfSpecIn.copyWith(...)` or like so:`instanceOfSpecIn.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$SpecInCWProxy get copyWith => _$SpecInCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

SpecIn _$SpecInFromJson(Map<String, dynamic> json) =>
    $checkedCreate('SpecIn', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['label', 'value']);
      final val = SpecIn(
        label: $checkedConvert('label', (v) => v as String),
        value: $checkedConvert('value', (v) => v as String),
      );
      return val;
    });

Map<String, dynamic> _$SpecInToJson(SpecIn instance) => <String, dynamic>{
  'label': instance.label,
  'value': instance.value,
};
