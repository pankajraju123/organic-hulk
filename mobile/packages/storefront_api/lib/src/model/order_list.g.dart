// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'order_list.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$OrderListCWProxy {
  OrderList data(List<OrderSummaryOut> data);

  OrderList nextCursor(String? nextCursor);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderList(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderList call({List<OrderSummaryOut> data, String? nextCursor});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfOrderList.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfOrderList.copyWith.fieldName(...)`
class _$OrderListCWProxyImpl implements _$OrderListCWProxy {
  const _$OrderListCWProxyImpl(this._value);

  final OrderList _value;

  @override
  OrderList data(List<OrderSummaryOut> data) => this(data: data);

  @override
  OrderList nextCursor(String? nextCursor) => this(nextCursor: nextCursor);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderList(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderList call({
    Object? data = const $CopyWithPlaceholder(),
    Object? nextCursor = const $CopyWithPlaceholder(),
  }) {
    return OrderList(
      data: data == const $CopyWithPlaceholder()
          ? _value.data
          // ignore: cast_nullable_to_non_nullable
          : data as List<OrderSummaryOut>,
      nextCursor: nextCursor == const $CopyWithPlaceholder()
          ? _value.nextCursor
          // ignore: cast_nullable_to_non_nullable
          : nextCursor as String?,
    );
  }
}

extension $OrderListCopyWith on OrderList {
  /// Returns a callable class that can be used as follows: `instanceOfOrderList.copyWith(...)` or like so:`instanceOfOrderList.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$OrderListCWProxy get copyWith => _$OrderListCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OrderList _$OrderListFromJson(Map<String, dynamic> json) =>
    $checkedCreate('OrderList', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['data', 'next_cursor']);
      final val = OrderList(
        data: $checkedConvert(
          'data',
          (v) => (v as List<dynamic>)
              .map((e) => OrderSummaryOut.fromJson(e as Map<String, dynamic>))
              .toList(),
        ),
        nextCursor: $checkedConvert('next_cursor', (v) => v as String?),
      );
      return val;
    }, fieldKeyMap: const {'nextCursor': 'next_cursor'});

Map<String, dynamic> _$OrderListToJson(OrderList instance) => <String, dynamic>{
  'data': instance.data.map((e) => e.toJson()).toList(),
  'next_cursor': instance.nextCursor,
};
