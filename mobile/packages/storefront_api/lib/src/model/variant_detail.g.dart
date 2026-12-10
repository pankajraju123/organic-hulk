// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'variant_detail.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$VariantDetailCWProxy {
  VariantDetail availableQuantity(int availableQuantity);

  VariantDetail gstIncluded(Money gstIncluded);

  VariantDetail gstRateBps(int gstRateBps);

  VariantDetail id(String id);

  VariantDetail inStock(bool inStock);

  VariantDetail name(String name);

  VariantDetail options(Map<String, Object> options);

  VariantDetail price(Money price);

  VariantDetail sku(String sku);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `VariantDetail(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// VariantDetail(...).copyWith(id: 12, name: "My name")
  /// ````
  VariantDetail call({
    int availableQuantity,
    Money gstIncluded,
    int gstRateBps,
    String id,
    bool inStock,
    String name,
    Map<String, Object> options,
    Money price,
    String sku,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfVariantDetail.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfVariantDetail.copyWith.fieldName(...)`
class _$VariantDetailCWProxyImpl implements _$VariantDetailCWProxy {
  const _$VariantDetailCWProxyImpl(this._value);

  final VariantDetail _value;

  @override
  VariantDetail availableQuantity(int availableQuantity) =>
      this(availableQuantity: availableQuantity);

  @override
  VariantDetail gstIncluded(Money gstIncluded) =>
      this(gstIncluded: gstIncluded);

  @override
  VariantDetail gstRateBps(int gstRateBps) => this(gstRateBps: gstRateBps);

  @override
  VariantDetail id(String id) => this(id: id);

  @override
  VariantDetail inStock(bool inStock) => this(inStock: inStock);

  @override
  VariantDetail name(String name) => this(name: name);

  @override
  VariantDetail options(Map<String, Object> options) => this(options: options);

  @override
  VariantDetail price(Money price) => this(price: price);

  @override
  VariantDetail sku(String sku) => this(sku: sku);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `VariantDetail(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// VariantDetail(...).copyWith(id: 12, name: "My name")
  /// ````
  VariantDetail call({
    Object? availableQuantity = const $CopyWithPlaceholder(),
    Object? gstIncluded = const $CopyWithPlaceholder(),
    Object? gstRateBps = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? inStock = const $CopyWithPlaceholder(),
    Object? name = const $CopyWithPlaceholder(),
    Object? options = const $CopyWithPlaceholder(),
    Object? price = const $CopyWithPlaceholder(),
    Object? sku = const $CopyWithPlaceholder(),
  }) {
    return VariantDetail(
      availableQuantity: availableQuantity == const $CopyWithPlaceholder()
          ? _value.availableQuantity
          // ignore: cast_nullable_to_non_nullable
          : availableQuantity as int,
      gstIncluded: gstIncluded == const $CopyWithPlaceholder()
          ? _value.gstIncluded
          // ignore: cast_nullable_to_non_nullable
          : gstIncluded as Money,
      gstRateBps: gstRateBps == const $CopyWithPlaceholder()
          ? _value.gstRateBps
          // ignore: cast_nullable_to_non_nullable
          : gstRateBps as int,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      inStock: inStock == const $CopyWithPlaceholder()
          ? _value.inStock
          // ignore: cast_nullable_to_non_nullable
          : inStock as bool,
      name: name == const $CopyWithPlaceholder()
          ? _value.name
          // ignore: cast_nullable_to_non_nullable
          : name as String,
      options: options == const $CopyWithPlaceholder()
          ? _value.options
          // ignore: cast_nullable_to_non_nullable
          : options as Map<String, Object>,
      price: price == const $CopyWithPlaceholder()
          ? _value.price
          // ignore: cast_nullable_to_non_nullable
          : price as Money,
      sku: sku == const $CopyWithPlaceholder()
          ? _value.sku
          // ignore: cast_nullable_to_non_nullable
          : sku as String,
    );
  }
}

extension $VariantDetailCopyWith on VariantDetail {
  /// Returns a callable class that can be used as follows: `instanceOfVariantDetail.copyWith(...)` or like so:`instanceOfVariantDetail.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$VariantDetailCWProxy get copyWith => _$VariantDetailCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

VariantDetail _$VariantDetailFromJson(
  Map<String, dynamic> json,
) => $checkedCreate(
  'VariantDetail',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'available_quantity',
        'gst_included',
        'gst_rate_bps',
        'id',
        'in_stock',
        'name',
        'options',
        'price',
        'sku',
      ],
    );
    final val = VariantDetail(
      availableQuantity: $checkedConvert(
        'available_quantity',
        (v) => (v as num).toInt(),
      ),
      gstIncluded: $checkedConvert(
        'gst_included',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      gstRateBps: $checkedConvert('gst_rate_bps', (v) => (v as num).toInt()),
      id: $checkedConvert('id', (v) => v as String),
      inStock: $checkedConvert('in_stock', (v) => v as bool),
      name: $checkedConvert('name', (v) => v as String),
      options: $checkedConvert(
        'options',
        (v) =>
            (v as Map<String, dynamic>).map((k, e) => MapEntry(k, e as Object)),
      ),
      price: $checkedConvert(
        'price',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      sku: $checkedConvert('sku', (v) => v as String),
    );
    return val;
  },
  fieldKeyMap: const {
    'availableQuantity': 'available_quantity',
    'gstIncluded': 'gst_included',
    'gstRateBps': 'gst_rate_bps',
    'inStock': 'in_stock',
  },
);

Map<String, dynamic> _$VariantDetailToJson(VariantDetail instance) =>
    <String, dynamic>{
      'available_quantity': instance.availableQuantity,
      'gst_included': instance.gstIncluded.toJson(),
      'gst_rate_bps': instance.gstRateBps,
      'id': instance.id,
      'in_stock': instance.inStock,
      'name': instance.name,
      'options': instance.options,
      'price': instance.price.toJson(),
      'sku': instance.sku,
    };
