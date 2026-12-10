// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'cart_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$CartOutCWProxy {
  CartOut canCheckout(bool canCheckout);

  CartOut delivery(CartOutDeliveryEnum delivery);

  CartOut itemCount(int itemCount);

  CartOut items(List<CartItemOut> items);

  CartOut maxQuantityPerItem(int maxQuantityPerItem);

  CartOut summary(CartSummary summary);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CartOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CartOut(...).copyWith(id: 12, name: "My name")
  /// ````
  CartOut call({
    bool canCheckout,
    CartOutDeliveryEnum delivery,
    int itemCount,
    List<CartItemOut> items,
    int maxQuantityPerItem,
    CartSummary summary,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfCartOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfCartOut.copyWith.fieldName(...)`
class _$CartOutCWProxyImpl implements _$CartOutCWProxy {
  const _$CartOutCWProxyImpl(this._value);

  final CartOut _value;

  @override
  CartOut canCheckout(bool canCheckout) => this(canCheckout: canCheckout);

  @override
  CartOut delivery(CartOutDeliveryEnum delivery) => this(delivery: delivery);

  @override
  CartOut itemCount(int itemCount) => this(itemCount: itemCount);

  @override
  CartOut items(List<CartItemOut> items) => this(items: items);

  @override
  CartOut maxQuantityPerItem(int maxQuantityPerItem) =>
      this(maxQuantityPerItem: maxQuantityPerItem);

  @override
  CartOut summary(CartSummary summary) => this(summary: summary);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CartOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CartOut(...).copyWith(id: 12, name: "My name")
  /// ````
  CartOut call({
    Object? canCheckout = const $CopyWithPlaceholder(),
    Object? delivery = const $CopyWithPlaceholder(),
    Object? itemCount = const $CopyWithPlaceholder(),
    Object? items = const $CopyWithPlaceholder(),
    Object? maxQuantityPerItem = const $CopyWithPlaceholder(),
    Object? summary = const $CopyWithPlaceholder(),
  }) {
    return CartOut(
      canCheckout: canCheckout == const $CopyWithPlaceholder()
          ? _value.canCheckout
          // ignore: cast_nullable_to_non_nullable
          : canCheckout as bool,
      delivery: delivery == const $CopyWithPlaceholder()
          ? _value.delivery
          // ignore: cast_nullable_to_non_nullable
          : delivery as CartOutDeliveryEnum,
      itemCount: itemCount == const $CopyWithPlaceholder()
          ? _value.itemCount
          // ignore: cast_nullable_to_non_nullable
          : itemCount as int,
      items: items == const $CopyWithPlaceholder()
          ? _value.items
          // ignore: cast_nullable_to_non_nullable
          : items as List<CartItemOut>,
      maxQuantityPerItem: maxQuantityPerItem == const $CopyWithPlaceholder()
          ? _value.maxQuantityPerItem
          // ignore: cast_nullable_to_non_nullable
          : maxQuantityPerItem as int,
      summary: summary == const $CopyWithPlaceholder()
          ? _value.summary
          // ignore: cast_nullable_to_non_nullable
          : summary as CartSummary,
    );
  }
}

extension $CartOutCopyWith on CartOut {
  /// Returns a callable class that can be used as follows: `instanceOfCartOut.copyWith(...)` or like so:`instanceOfCartOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$CartOutCWProxy get copyWith => _$CartOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

CartOut _$CartOutFromJson(Map<String, dynamic> json) => $checkedCreate(
  'CartOut',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'can_checkout',
        'delivery',
        'item_count',
        'items',
        'max_quantity_per_item',
        'summary',
      ],
    );
    final val = CartOut(
      canCheckout: $checkedConvert('can_checkout', (v) => v as bool),
      delivery: $checkedConvert(
        'delivery',
        (v) => $enumDecode(_$CartOutDeliveryEnumEnumMap, v),
      ),
      itemCount: $checkedConvert('item_count', (v) => (v as num).toInt()),
      items: $checkedConvert(
        'items',
        (v) => (v as List<dynamic>)
            .map((e) => CartItemOut.fromJson(e as Map<String, dynamic>))
            .toList(),
      ),
      maxQuantityPerItem: $checkedConvert(
        'max_quantity_per_item',
        (v) => (v as num).toInt(),
      ),
      summary: $checkedConvert(
        'summary',
        (v) => CartSummary.fromJson(v as Map<String, dynamic>),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'canCheckout': 'can_checkout',
    'itemCount': 'item_count',
    'maxQuantityPerItem': 'max_quantity_per_item',
  },
);

Map<String, dynamic> _$CartOutToJson(CartOut instance) => <String, dynamic>{
  'can_checkout': instance.canCheckout,
  'delivery': _$CartOutDeliveryEnumEnumMap[instance.delivery]!,
  'item_count': instance.itemCount,
  'items': instance.items.map((e) => e.toJson()).toList(),
  'max_quantity_per_item': instance.maxQuantityPerItem,
  'summary': instance.summary.toJson(),
};

const _$CartOutDeliveryEnumEnumMap = {
  CartOutDeliveryEnum.free: 'free',
  CartOutDeliveryEnum.charged: 'charged',
  CartOutDeliveryEnum.none: 'none',
};
