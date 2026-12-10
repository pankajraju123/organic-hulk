// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'order_gst.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$OrderGstCWProxy {
  OrderGst cgst(Money cgst);

  OrderGst deliveryGst(Money deliveryGst);

  OrderGst deliveryGstRateBps(int deliveryGstRateBps);

  OrderGst igst(Money igst);

  OrderGst placeOfSupplyStateCode(String placeOfSupplyStateCode);

  OrderGst sellerStateCode(String sellerStateCode);

  OrderGst sgst(Money sgst);

  OrderGst supplyType(OrderGstSupplyTypeEnum supplyType);

  OrderGst total(Money total);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderGst(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderGst(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderGst call({
    Money cgst,
    Money deliveryGst,
    int deliveryGstRateBps,
    Money igst,
    String placeOfSupplyStateCode,
    String sellerStateCode,
    Money sgst,
    OrderGstSupplyTypeEnum supplyType,
    Money total,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfOrderGst.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfOrderGst.copyWith.fieldName(...)`
class _$OrderGstCWProxyImpl implements _$OrderGstCWProxy {
  const _$OrderGstCWProxyImpl(this._value);

  final OrderGst _value;

  @override
  OrderGst cgst(Money cgst) => this(cgst: cgst);

  @override
  OrderGst deliveryGst(Money deliveryGst) => this(deliveryGst: deliveryGst);

  @override
  OrderGst deliveryGstRateBps(int deliveryGstRateBps) =>
      this(deliveryGstRateBps: deliveryGstRateBps);

  @override
  OrderGst igst(Money igst) => this(igst: igst);

  @override
  OrderGst placeOfSupplyStateCode(String placeOfSupplyStateCode) =>
      this(placeOfSupplyStateCode: placeOfSupplyStateCode);

  @override
  OrderGst sellerStateCode(String sellerStateCode) =>
      this(sellerStateCode: sellerStateCode);

  @override
  OrderGst sgst(Money sgst) => this(sgst: sgst);

  @override
  OrderGst supplyType(OrderGstSupplyTypeEnum supplyType) =>
      this(supplyType: supplyType);

  @override
  OrderGst total(Money total) => this(total: total);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderGst(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderGst(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderGst call({
    Object? cgst = const $CopyWithPlaceholder(),
    Object? deliveryGst = const $CopyWithPlaceholder(),
    Object? deliveryGstRateBps = const $CopyWithPlaceholder(),
    Object? igst = const $CopyWithPlaceholder(),
    Object? placeOfSupplyStateCode = const $CopyWithPlaceholder(),
    Object? sellerStateCode = const $CopyWithPlaceholder(),
    Object? sgst = const $CopyWithPlaceholder(),
    Object? supplyType = const $CopyWithPlaceholder(),
    Object? total = const $CopyWithPlaceholder(),
  }) {
    return OrderGst(
      cgst: cgst == const $CopyWithPlaceholder()
          ? _value.cgst
          // ignore: cast_nullable_to_non_nullable
          : cgst as Money,
      deliveryGst: deliveryGst == const $CopyWithPlaceholder()
          ? _value.deliveryGst
          // ignore: cast_nullable_to_non_nullable
          : deliveryGst as Money,
      deliveryGstRateBps: deliveryGstRateBps == const $CopyWithPlaceholder()
          ? _value.deliveryGstRateBps
          // ignore: cast_nullable_to_non_nullable
          : deliveryGstRateBps as int,
      igst: igst == const $CopyWithPlaceholder()
          ? _value.igst
          // ignore: cast_nullable_to_non_nullable
          : igst as Money,
      placeOfSupplyStateCode:
          placeOfSupplyStateCode == const $CopyWithPlaceholder()
          ? _value.placeOfSupplyStateCode
          // ignore: cast_nullable_to_non_nullable
          : placeOfSupplyStateCode as String,
      sellerStateCode: sellerStateCode == const $CopyWithPlaceholder()
          ? _value.sellerStateCode
          // ignore: cast_nullable_to_non_nullable
          : sellerStateCode as String,
      sgst: sgst == const $CopyWithPlaceholder()
          ? _value.sgst
          // ignore: cast_nullable_to_non_nullable
          : sgst as Money,
      supplyType: supplyType == const $CopyWithPlaceholder()
          ? _value.supplyType
          // ignore: cast_nullable_to_non_nullable
          : supplyType as OrderGstSupplyTypeEnum,
      total: total == const $CopyWithPlaceholder()
          ? _value.total
          // ignore: cast_nullable_to_non_nullable
          : total as Money,
    );
  }
}

extension $OrderGstCopyWith on OrderGst {
  /// Returns a callable class that can be used as follows: `instanceOfOrderGst.copyWith(...)` or like so:`instanceOfOrderGst.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$OrderGstCWProxy get copyWith => _$OrderGstCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OrderGst _$OrderGstFromJson(Map<String, dynamic> json) => $checkedCreate(
  'OrderGst',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'cgst',
        'delivery_gst',
        'delivery_gst_rate_bps',
        'igst',
        'place_of_supply_state_code',
        'seller_state_code',
        'sgst',
        'supply_type',
        'total',
      ],
    );
    final val = OrderGst(
      cgst: $checkedConvert(
        'cgst',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      deliveryGst: $checkedConvert(
        'delivery_gst',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      deliveryGstRateBps: $checkedConvert(
        'delivery_gst_rate_bps',
        (v) => (v as num).toInt(),
      ),
      igst: $checkedConvert(
        'igst',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      placeOfSupplyStateCode: $checkedConvert(
        'place_of_supply_state_code',
        (v) => v as String,
      ),
      sellerStateCode: $checkedConvert('seller_state_code', (v) => v as String),
      sgst: $checkedConvert(
        'sgst',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      supplyType: $checkedConvert(
        'supply_type',
        (v) => $enumDecode(_$OrderGstSupplyTypeEnumEnumMap, v),
      ),
      total: $checkedConvert(
        'total',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'deliveryGst': 'delivery_gst',
    'deliveryGstRateBps': 'delivery_gst_rate_bps',
    'placeOfSupplyStateCode': 'place_of_supply_state_code',
    'sellerStateCode': 'seller_state_code',
    'supplyType': 'supply_type',
  },
);

Map<String, dynamic> _$OrderGstToJson(OrderGst instance) => <String, dynamic>{
  'cgst': instance.cgst.toJson(),
  'delivery_gst': instance.deliveryGst.toJson(),
  'delivery_gst_rate_bps': instance.deliveryGstRateBps,
  'igst': instance.igst.toJson(),
  'place_of_supply_state_code': instance.placeOfSupplyStateCode,
  'seller_state_code': instance.sellerStateCode,
  'sgst': instance.sgst.toJson(),
  'supply_type': _$OrderGstSupplyTypeEnumEnumMap[instance.supplyType]!,
  'total': instance.total.toJson(),
};

const _$OrderGstSupplyTypeEnumEnumMap = {
  OrderGstSupplyTypeEnum.intraState: 'intra_state',
  OrderGstSupplyTypeEnum.interState: 'inter_state',
};
