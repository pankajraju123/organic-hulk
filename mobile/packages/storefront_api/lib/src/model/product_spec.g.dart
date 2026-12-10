// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'product_spec.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ProductSpecCWProxy {
  ProductSpec label(String label);

  ProductSpec value(String value);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductSpec(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductSpec(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductSpec call({String label, String value});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfProductSpec.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfProductSpec.copyWith.fieldName(...)`
class _$ProductSpecCWProxyImpl implements _$ProductSpecCWProxy {
  const _$ProductSpecCWProxyImpl(this._value);

  final ProductSpec _value;

  @override
  ProductSpec label(String label) => this(label: label);

  @override
  ProductSpec value(String value) => this(value: value);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductSpec(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductSpec(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductSpec call({
    Object? label = const $CopyWithPlaceholder(),
    Object? value = const $CopyWithPlaceholder(),
  }) {
    return ProductSpec(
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

extension $ProductSpecCopyWith on ProductSpec {
  /// Returns a callable class that can be used as follows: `instanceOfProductSpec.copyWith(...)` or like so:`instanceOfProductSpec.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ProductSpecCWProxy get copyWith => _$ProductSpecCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ProductSpec _$ProductSpecFromJson(Map<String, dynamic> json) =>
    $checkedCreate('ProductSpec', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['label', 'value']);
      final val = ProductSpec(
        label: $checkedConvert('label', (v) => v as String),
        value: $checkedConvert('value', (v) => v as String),
      );
      return val;
    });

Map<String, dynamic> _$ProductSpecToJson(ProductSpec instance) =>
    <String, dynamic>{'label': instance.label, 'value': instance.value};
