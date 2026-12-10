// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'order_item_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$OrderItemOutCWProxy {
  OrderItemOut gst(GstBreakdown gst);

  OrderItemOut gstRateBps(int gstRateBps);

  OrderItemOut hsnCode(String? hsnCode);

  OrderItemOut lineTotal(Money lineTotal);

  OrderItemOut quantity(int quantity);

  OrderItemOut sku(String sku);

  OrderItemOut title(String title);

  OrderItemOut unitPrice(Money unitPrice);

  OrderItemOut variantId(String variantId);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderItemOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderItemOut(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderItemOut call({
    GstBreakdown gst,
    int gstRateBps,
    String? hsnCode,
    Money lineTotal,
    int quantity,
    String sku,
    String title,
    Money unitPrice,
    String variantId,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfOrderItemOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfOrderItemOut.copyWith.fieldName(...)`
class _$OrderItemOutCWProxyImpl implements _$OrderItemOutCWProxy {
  const _$OrderItemOutCWProxyImpl(this._value);

  final OrderItemOut _value;

  @override
  OrderItemOut gst(GstBreakdown gst) => this(gst: gst);

  @override
  OrderItemOut gstRateBps(int gstRateBps) => this(gstRateBps: gstRateBps);

  @override
  OrderItemOut hsnCode(String? hsnCode) => this(hsnCode: hsnCode);

  @override
  OrderItemOut lineTotal(Money lineTotal) => this(lineTotal: lineTotal);

  @override
  OrderItemOut quantity(int quantity) => this(quantity: quantity);

  @override
  OrderItemOut sku(String sku) => this(sku: sku);

  @override
  OrderItemOut title(String title) => this(title: title);

  @override
  OrderItemOut unitPrice(Money unitPrice) => this(unitPrice: unitPrice);

  @override
  OrderItemOut variantId(String variantId) => this(variantId: variantId);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderItemOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderItemOut(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderItemOut call({
    Object? gst = const $CopyWithPlaceholder(),
    Object? gstRateBps = const $CopyWithPlaceholder(),
    Object? hsnCode = const $CopyWithPlaceholder(),
    Object? lineTotal = const $CopyWithPlaceholder(),
    Object? quantity = const $CopyWithPlaceholder(),
    Object? sku = const $CopyWithPlaceholder(),
    Object? title = const $CopyWithPlaceholder(),
    Object? unitPrice = const $CopyWithPlaceholder(),
    Object? variantId = const $CopyWithPlaceholder(),
  }) {
    return OrderItemOut(
      gst: gst == const $CopyWithPlaceholder()
          ? _value.gst
          // ignore: cast_nullable_to_non_nullable
          : gst as GstBreakdown,
      gstRateBps: gstRateBps == const $CopyWithPlaceholder()
          ? _value.gstRateBps
          // ignore: cast_nullable_to_non_nullable
          : gstRateBps as int,
      hsnCode: hsnCode == const $CopyWithPlaceholder()
          ? _value.hsnCode
          // ignore: cast_nullable_to_non_nullable
          : hsnCode as String?,
      lineTotal: lineTotal == const $CopyWithPlaceholder()
          ? _value.lineTotal
          // ignore: cast_nullable_to_non_nullable
          : lineTotal as Money,
      quantity: quantity == const $CopyWithPlaceholder()
          ? _value.quantity
          // ignore: cast_nullable_to_non_nullable
          : quantity as int,
      sku: sku == const $CopyWithPlaceholder()
          ? _value.sku
          // ignore: cast_nullable_to_non_nullable
          : sku as String,
      title: title == const $CopyWithPlaceholder()
          ? _value.title
          // ignore: cast_nullable_to_non_nullable
          : title as String,
      unitPrice: unitPrice == const $CopyWithPlaceholder()
          ? _value.unitPrice
          // ignore: cast_nullable_to_non_nullable
          : unitPrice as Money,
      variantId: variantId == const $CopyWithPlaceholder()
          ? _value.variantId
          // ignore: cast_nullable_to_non_nullable
          : variantId as String,
    );
  }
}

extension $OrderItemOutCopyWith on OrderItemOut {
  /// Returns a callable class that can be used as follows: `instanceOfOrderItemOut.copyWith(...)` or like so:`instanceOfOrderItemOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$OrderItemOutCWProxy get copyWith => _$OrderItemOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OrderItemOut _$OrderItemOutFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'OrderItemOut',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'gst',
            'gst_rate_bps',
            'hsn_code',
            'line_total',
            'quantity',
            'sku',
            'title',
            'unit_price',
            'variant_id',
          ],
        );
        final val = OrderItemOut(
          gst: $checkedConvert(
            'gst',
            (v) => GstBreakdown.fromJson(v as Map<String, dynamic>),
          ),
          gstRateBps: $checkedConvert(
            'gst_rate_bps',
            (v) => (v as num).toInt(),
          ),
          hsnCode: $checkedConvert('hsn_code', (v) => v as String?),
          lineTotal: $checkedConvert(
            'line_total',
            (v) => Money.fromJson(v as Map<String, dynamic>),
          ),
          quantity: $checkedConvert('quantity', (v) => (v as num).toInt()),
          sku: $checkedConvert('sku', (v) => v as String),
          title: $checkedConvert('title', (v) => v as String),
          unitPrice: $checkedConvert(
            'unit_price',
            (v) => Money.fromJson(v as Map<String, dynamic>),
          ),
          variantId: $checkedConvert('variant_id', (v) => v as String),
        );
        return val;
      },
      fieldKeyMap: const {
        'gstRateBps': 'gst_rate_bps',
        'hsnCode': 'hsn_code',
        'lineTotal': 'line_total',
        'unitPrice': 'unit_price',
        'variantId': 'variant_id',
      },
    );

Map<String, dynamic> _$OrderItemOutToJson(OrderItemOut instance) =>
    <String, dynamic>{
      'gst': instance.gst.toJson(),
      'gst_rate_bps': instance.gstRateBps,
      'hsn_code': instance.hsnCode,
      'line_total': instance.lineTotal.toJson(),
      'quantity': instance.quantity,
      'sku': instance.sku,
      'title': instance.title,
      'unit_price': instance.unitPrice.toJson(),
      'variant_id': instance.variantId,
    };
