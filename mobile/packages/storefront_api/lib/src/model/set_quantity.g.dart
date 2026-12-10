// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'set_quantity.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$SetQuantityCWProxy {
  SetQuantity quantity(int quantity);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `SetQuantity(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// SetQuantity(...).copyWith(id: 12, name: "My name")
  /// ````
  SetQuantity call({int quantity});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfSetQuantity.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfSetQuantity.copyWith.fieldName(...)`
class _$SetQuantityCWProxyImpl implements _$SetQuantityCWProxy {
  const _$SetQuantityCWProxyImpl(this._value);

  final SetQuantity _value;

  @override
  SetQuantity quantity(int quantity) => this(quantity: quantity);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `SetQuantity(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// SetQuantity(...).copyWith(id: 12, name: "My name")
  /// ````
  SetQuantity call({Object? quantity = const $CopyWithPlaceholder()}) {
    return SetQuantity(
      quantity: quantity == const $CopyWithPlaceholder()
          ? _value.quantity
          // ignore: cast_nullable_to_non_nullable
          : quantity as int,
    );
  }
}

extension $SetQuantityCopyWith on SetQuantity {
  /// Returns a callable class that can be used as follows: `instanceOfSetQuantity.copyWith(...)` or like so:`instanceOfSetQuantity.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$SetQuantityCWProxy get copyWith => _$SetQuantityCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

SetQuantity _$SetQuantityFromJson(Map<String, dynamic> json) =>
    $checkedCreate('SetQuantity', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['quantity']);
      final val = SetQuantity(
        quantity: $checkedConvert('quantity', (v) => (v as num).toInt()),
      );
      return val;
    });

Map<String, dynamic> _$SetQuantityToJson(SetQuantity instance) =>
    <String, dynamic>{'quantity': instance.quantity};
