// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'product_gst.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ProductGstCWProxy {
  ProductGst hsnCode(String? hsnCode);

  ProductGst pricesIncludeGst(bool? pricesIncludeGst);

  ProductGst rateBps(int rateBps);

  ProductGst slab(GstSlab? slab);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductGst(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductGst(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductGst call({
    String? hsnCode,
    bool? pricesIncludeGst,
    int rateBps,
    GstSlab? slab,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfProductGst.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfProductGst.copyWith.fieldName(...)`
class _$ProductGstCWProxyImpl implements _$ProductGstCWProxy {
  const _$ProductGstCWProxyImpl(this._value);

  final ProductGst _value;

  @override
  ProductGst hsnCode(String? hsnCode) => this(hsnCode: hsnCode);

  @override
  ProductGst pricesIncludeGst(bool? pricesIncludeGst) =>
      this(pricesIncludeGst: pricesIncludeGst);

  @override
  ProductGst rateBps(int rateBps) => this(rateBps: rateBps);

  @override
  ProductGst slab(GstSlab? slab) => this(slab: slab);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductGst(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductGst(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductGst call({
    Object? hsnCode = const $CopyWithPlaceholder(),
    Object? pricesIncludeGst = const $CopyWithPlaceholder(),
    Object? rateBps = const $CopyWithPlaceholder(),
    Object? slab = const $CopyWithPlaceholder(),
  }) {
    return ProductGst(
      hsnCode: hsnCode == const $CopyWithPlaceholder()
          ? _value.hsnCode
          // ignore: cast_nullable_to_non_nullable
          : hsnCode as String?,
      pricesIncludeGst: pricesIncludeGst == const $CopyWithPlaceholder()
          ? _value.pricesIncludeGst
          // ignore: cast_nullable_to_non_nullable
          : pricesIncludeGst as bool?,
      rateBps: rateBps == const $CopyWithPlaceholder()
          ? _value.rateBps
          // ignore: cast_nullable_to_non_nullable
          : rateBps as int,
      slab: slab == const $CopyWithPlaceholder()
          ? _value.slab
          // ignore: cast_nullable_to_non_nullable
          : slab as GstSlab?,
    );
  }
}

extension $ProductGstCopyWith on ProductGst {
  /// Returns a callable class that can be used as follows: `instanceOfProductGst.copyWith(...)` or like so:`instanceOfProductGst.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ProductGstCWProxy get copyWith => _$ProductGstCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ProductGst _$ProductGstFromJson(Map<String, dynamic> json) => $checkedCreate(
  'ProductGst',
  json,
  ($checkedConvert) {
    $checkKeys(json, requiredKeys: const ['hsn_code', 'rate_bps', 'slab']);
    final val = ProductGst(
      hsnCode: $checkedConvert('hsn_code', (v) => v as String?),
      pricesIncludeGst: $checkedConvert(
        'prices_include_gst',
        (v) => v as bool? ?? true,
      ),
      rateBps: $checkedConvert('rate_bps', (v) => (v as num).toInt()),
      slab: $checkedConvert(
        'slab',
        (v) => v == null ? null : GstSlab.fromJson(v as Map<String, dynamic>),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'hsnCode': 'hsn_code',
    'pricesIncludeGst': 'prices_include_gst',
    'rateBps': 'rate_bps',
  },
);

Map<String, dynamic> _$ProductGstToJson(ProductGst instance) =>
    <String, dynamic>{
      'hsn_code': instance.hsnCode,
      'prices_include_gst': ?instance.pricesIncludeGst,
      'rate_bps': instance.rateBps,
      'slab': instance.slab?.toJson(),
    };
