// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_variant_create.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminVariantCreateCWProxy {
  AdminVariantCreate isActive(bool? isActive);

  AdminVariantCreate name(String name);

  AdminVariantCreate onHand(int? onHand);

  AdminVariantCreate options(Map<String, String>? options);

  AdminVariantCreate priceAmount(int priceAmount);

  AdminVariantCreate sku(String sku);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminVariantCreate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminVariantCreate(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminVariantCreate call({
    bool? isActive,
    String name,
    int? onHand,
    Map<String, String>? options,
    int priceAmount,
    String sku,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminVariantCreate.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminVariantCreate.copyWith.fieldName(...)`
class _$AdminVariantCreateCWProxyImpl implements _$AdminVariantCreateCWProxy {
  const _$AdminVariantCreateCWProxyImpl(this._value);

  final AdminVariantCreate _value;

  @override
  AdminVariantCreate isActive(bool? isActive) => this(isActive: isActive);

  @override
  AdminVariantCreate name(String name) => this(name: name);

  @override
  AdminVariantCreate onHand(int? onHand) => this(onHand: onHand);

  @override
  AdminVariantCreate options(Map<String, String>? options) =>
      this(options: options);

  @override
  AdminVariantCreate priceAmount(int priceAmount) =>
      this(priceAmount: priceAmount);

  @override
  AdminVariantCreate sku(String sku) => this(sku: sku);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminVariantCreate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminVariantCreate(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminVariantCreate call({
    Object? isActive = const $CopyWithPlaceholder(),
    Object? name = const $CopyWithPlaceholder(),
    Object? onHand = const $CopyWithPlaceholder(),
    Object? options = const $CopyWithPlaceholder(),
    Object? priceAmount = const $CopyWithPlaceholder(),
    Object? sku = const $CopyWithPlaceholder(),
  }) {
    return AdminVariantCreate(
      isActive: isActive == const $CopyWithPlaceholder()
          ? _value.isActive
          // ignore: cast_nullable_to_non_nullable
          : isActive as bool?,
      name: name == const $CopyWithPlaceholder()
          ? _value.name
          // ignore: cast_nullable_to_non_nullable
          : name as String,
      onHand: onHand == const $CopyWithPlaceholder()
          ? _value.onHand
          // ignore: cast_nullable_to_non_nullable
          : onHand as int?,
      options: options == const $CopyWithPlaceholder()
          ? _value.options
          // ignore: cast_nullable_to_non_nullable
          : options as Map<String, String>?,
      priceAmount: priceAmount == const $CopyWithPlaceholder()
          ? _value.priceAmount
          // ignore: cast_nullable_to_non_nullable
          : priceAmount as int,
      sku: sku == const $CopyWithPlaceholder()
          ? _value.sku
          // ignore: cast_nullable_to_non_nullable
          : sku as String,
    );
  }
}

extension $AdminVariantCreateCopyWith on AdminVariantCreate {
  /// Returns a callable class that can be used as follows: `instanceOfAdminVariantCreate.copyWith(...)` or like so:`instanceOfAdminVariantCreate.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminVariantCreateCWProxy get copyWith =>
      _$AdminVariantCreateCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminVariantCreate _$AdminVariantCreateFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'AdminVariantCreate',
      json,
      ($checkedConvert) {
        $checkKeys(json, requiredKeys: const ['name', 'price_amount', 'sku']);
        final val = AdminVariantCreate(
          isActive: $checkedConvert('is_active', (v) => v as bool? ?? true),
          name: $checkedConvert('name', (v) => v as String),
          onHand: $checkedConvert('on_hand', (v) => (v as num?)?.toInt() ?? 0),
          options: $checkedConvert(
            'options',
            (v) => (v as Map<String, dynamic>?)?.map(
              (k, e) => MapEntry(k, e as String),
            ),
          ),
          priceAmount: $checkedConvert(
            'price_amount',
            (v) => (v as num).toInt(),
          ),
          sku: $checkedConvert('sku', (v) => v as String),
        );
        return val;
      },
      fieldKeyMap: const {
        'isActive': 'is_active',
        'onHand': 'on_hand',
        'priceAmount': 'price_amount',
      },
    );

Map<String, dynamic> _$AdminVariantCreateToJson(AdminVariantCreate instance) =>
    <String, dynamic>{
      'is_active': ?instance.isActive,
      'name': instance.name,
      'on_hand': ?instance.onHand,
      'options': ?instance.options,
      'price_amount': instance.priceAmount,
      'sku': instance.sku,
    };
