// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'cart_summary.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$CartSummaryCWProxy {
  CartSummary amountToFreeDelivery(Money amountToFreeDelivery);

  CartSummary deliveryCharge(Money deliveryCharge);

  CartSummary freeDeliveryThreshold(Money freeDeliveryThreshold);

  CartSummary gstIncluded(Money gstIncluded);

  CartSummary subtotal(Money subtotal);

  CartSummary total(Money total);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CartSummary(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CartSummary(...).copyWith(id: 12, name: "My name")
  /// ````
  CartSummary call({
    Money amountToFreeDelivery,
    Money deliveryCharge,
    Money freeDeliveryThreshold,
    Money gstIncluded,
    Money subtotal,
    Money total,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfCartSummary.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfCartSummary.copyWith.fieldName(...)`
class _$CartSummaryCWProxyImpl implements _$CartSummaryCWProxy {
  const _$CartSummaryCWProxyImpl(this._value);

  final CartSummary _value;

  @override
  CartSummary amountToFreeDelivery(Money amountToFreeDelivery) =>
      this(amountToFreeDelivery: amountToFreeDelivery);

  @override
  CartSummary deliveryCharge(Money deliveryCharge) =>
      this(deliveryCharge: deliveryCharge);

  @override
  CartSummary freeDeliveryThreshold(Money freeDeliveryThreshold) =>
      this(freeDeliveryThreshold: freeDeliveryThreshold);

  @override
  CartSummary gstIncluded(Money gstIncluded) => this(gstIncluded: gstIncluded);

  @override
  CartSummary subtotal(Money subtotal) => this(subtotal: subtotal);

  @override
  CartSummary total(Money total) => this(total: total);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CartSummary(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CartSummary(...).copyWith(id: 12, name: "My name")
  /// ````
  CartSummary call({
    Object? amountToFreeDelivery = const $CopyWithPlaceholder(),
    Object? deliveryCharge = const $CopyWithPlaceholder(),
    Object? freeDeliveryThreshold = const $CopyWithPlaceholder(),
    Object? gstIncluded = const $CopyWithPlaceholder(),
    Object? subtotal = const $CopyWithPlaceholder(),
    Object? total = const $CopyWithPlaceholder(),
  }) {
    return CartSummary(
      amountToFreeDelivery: amountToFreeDelivery == const $CopyWithPlaceholder()
          ? _value.amountToFreeDelivery
          // ignore: cast_nullable_to_non_nullable
          : amountToFreeDelivery as Money,
      deliveryCharge: deliveryCharge == const $CopyWithPlaceholder()
          ? _value.deliveryCharge
          // ignore: cast_nullable_to_non_nullable
          : deliveryCharge as Money,
      freeDeliveryThreshold:
          freeDeliveryThreshold == const $CopyWithPlaceholder()
          ? _value.freeDeliveryThreshold
          // ignore: cast_nullable_to_non_nullable
          : freeDeliveryThreshold as Money,
      gstIncluded: gstIncluded == const $CopyWithPlaceholder()
          ? _value.gstIncluded
          // ignore: cast_nullable_to_non_nullable
          : gstIncluded as Money,
      subtotal: subtotal == const $CopyWithPlaceholder()
          ? _value.subtotal
          // ignore: cast_nullable_to_non_nullable
          : subtotal as Money,
      total: total == const $CopyWithPlaceholder()
          ? _value.total
          // ignore: cast_nullable_to_non_nullable
          : total as Money,
    );
  }
}

extension $CartSummaryCopyWith on CartSummary {
  /// Returns a callable class that can be used as follows: `instanceOfCartSummary.copyWith(...)` or like so:`instanceOfCartSummary.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$CartSummaryCWProxy get copyWith => _$CartSummaryCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

CartSummary _$CartSummaryFromJson(Map<String, dynamic> json) => $checkedCreate(
  'CartSummary',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'amount_to_free_delivery',
        'delivery_charge',
        'free_delivery_threshold',
        'gst_included',
        'subtotal',
        'total',
      ],
    );
    final val = CartSummary(
      amountToFreeDelivery: $checkedConvert(
        'amount_to_free_delivery',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      deliveryCharge: $checkedConvert(
        'delivery_charge',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      freeDeliveryThreshold: $checkedConvert(
        'free_delivery_threshold',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      gstIncluded: $checkedConvert(
        'gst_included',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      subtotal: $checkedConvert(
        'subtotal',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      total: $checkedConvert(
        'total',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'amountToFreeDelivery': 'amount_to_free_delivery',
    'deliveryCharge': 'delivery_charge',
    'freeDeliveryThreshold': 'free_delivery_threshold',
    'gstIncluded': 'gst_included',
  },
);

Map<String, dynamic> _$CartSummaryToJson(CartSummary instance) =>
    <String, dynamic>{
      'amount_to_free_delivery': instance.amountToFreeDelivery.toJson(),
      'delivery_charge': instance.deliveryCharge.toJson(),
      'free_delivery_threshold': instance.freeDeliveryThreshold.toJson(),
      'gst_included': instance.gstIncluded.toJson(),
      'subtotal': instance.subtotal.toJson(),
      'total': instance.total.toJson(),
    };
