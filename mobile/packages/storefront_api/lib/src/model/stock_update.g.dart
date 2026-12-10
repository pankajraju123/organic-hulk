// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'stock_update.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$StockUpdateCWProxy {
  StockUpdate onHand(int onHand);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `StockUpdate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// StockUpdate(...).copyWith(id: 12, name: "My name")
  /// ````
  StockUpdate call({int onHand});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfStockUpdate.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfStockUpdate.copyWith.fieldName(...)`
class _$StockUpdateCWProxyImpl implements _$StockUpdateCWProxy {
  const _$StockUpdateCWProxyImpl(this._value);

  final StockUpdate _value;

  @override
  StockUpdate onHand(int onHand) => this(onHand: onHand);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `StockUpdate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// StockUpdate(...).copyWith(id: 12, name: "My name")
  /// ````
  StockUpdate call({Object? onHand = const $CopyWithPlaceholder()}) {
    return StockUpdate(
      onHand: onHand == const $CopyWithPlaceholder()
          ? _value.onHand
          // ignore: cast_nullable_to_non_nullable
          : onHand as int,
    );
  }
}

extension $StockUpdateCopyWith on StockUpdate {
  /// Returns a callable class that can be used as follows: `instanceOfStockUpdate.copyWith(...)` or like so:`instanceOfStockUpdate.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$StockUpdateCWProxy get copyWith => _$StockUpdateCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

StockUpdate _$StockUpdateFromJson(Map<String, dynamic> json) =>
    $checkedCreate('StockUpdate', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['on_hand']);
      final val = StockUpdate(
        onHand: $checkedConvert('on_hand', (v) => (v as num).toInt()),
      );
      return val;
    }, fieldKeyMap: const {'onHand': 'on_hand'});

Map<String, dynamic> _$StockUpdateToJson(StockUpdate instance) =>
    <String, dynamic>{'on_hand': instance.onHand};
