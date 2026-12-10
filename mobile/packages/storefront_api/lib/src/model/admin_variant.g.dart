// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_variant.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminVariantCWProxy {
  AdminVariant available(int available);

  AdminVariant id(String id);

  AdminVariant isActive(bool isActive);

  AdminVariant name(String name);

  AdminVariant onHand(int onHand);

  AdminVariant options(Map<String, Object> options);

  AdminVariant price(Money price);

  AdminVariant reserved(int reserved);

  AdminVariant sku(String sku);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminVariant(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminVariant(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminVariant call({
    int available,
    String id,
    bool isActive,
    String name,
    int onHand,
    Map<String, Object> options,
    Money price,
    int reserved,
    String sku,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminVariant.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminVariant.copyWith.fieldName(...)`
class _$AdminVariantCWProxyImpl implements _$AdminVariantCWProxy {
  const _$AdminVariantCWProxyImpl(this._value);

  final AdminVariant _value;

  @override
  AdminVariant available(int available) => this(available: available);

  @override
  AdminVariant id(String id) => this(id: id);

  @override
  AdminVariant isActive(bool isActive) => this(isActive: isActive);

  @override
  AdminVariant name(String name) => this(name: name);

  @override
  AdminVariant onHand(int onHand) => this(onHand: onHand);

  @override
  AdminVariant options(Map<String, Object> options) => this(options: options);

  @override
  AdminVariant price(Money price) => this(price: price);

  @override
  AdminVariant reserved(int reserved) => this(reserved: reserved);

  @override
  AdminVariant sku(String sku) => this(sku: sku);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminVariant(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminVariant(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminVariant call({
    Object? available = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? isActive = const $CopyWithPlaceholder(),
    Object? name = const $CopyWithPlaceholder(),
    Object? onHand = const $CopyWithPlaceholder(),
    Object? options = const $CopyWithPlaceholder(),
    Object? price = const $CopyWithPlaceholder(),
    Object? reserved = const $CopyWithPlaceholder(),
    Object? sku = const $CopyWithPlaceholder(),
  }) {
    return AdminVariant(
      available: available == const $CopyWithPlaceholder()
          ? _value.available
          // ignore: cast_nullable_to_non_nullable
          : available as int,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      isActive: isActive == const $CopyWithPlaceholder()
          ? _value.isActive
          // ignore: cast_nullable_to_non_nullable
          : isActive as bool,
      name: name == const $CopyWithPlaceholder()
          ? _value.name
          // ignore: cast_nullable_to_non_nullable
          : name as String,
      onHand: onHand == const $CopyWithPlaceholder()
          ? _value.onHand
          // ignore: cast_nullable_to_non_nullable
          : onHand as int,
      options: options == const $CopyWithPlaceholder()
          ? _value.options
          // ignore: cast_nullable_to_non_nullable
          : options as Map<String, Object>,
      price: price == const $CopyWithPlaceholder()
          ? _value.price
          // ignore: cast_nullable_to_non_nullable
          : price as Money,
      reserved: reserved == const $CopyWithPlaceholder()
          ? _value.reserved
          // ignore: cast_nullable_to_non_nullable
          : reserved as int,
      sku: sku == const $CopyWithPlaceholder()
          ? _value.sku
          // ignore: cast_nullable_to_non_nullable
          : sku as String,
    );
  }
}

extension $AdminVariantCopyWith on AdminVariant {
  /// Returns a callable class that can be used as follows: `instanceOfAdminVariant.copyWith(...)` or like so:`instanceOfAdminVariant.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminVariantCWProxy get copyWith => _$AdminVariantCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminVariant _$AdminVariantFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'AdminVariant',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'available',
            'id',
            'is_active',
            'name',
            'on_hand',
            'options',
            'price',
            'reserved',
            'sku',
          ],
        );
        final val = AdminVariant(
          available: $checkedConvert('available', (v) => (v as num).toInt()),
          id: $checkedConvert('id', (v) => v as String),
          isActive: $checkedConvert('is_active', (v) => v as bool),
          name: $checkedConvert('name', (v) => v as String),
          onHand: $checkedConvert('on_hand', (v) => (v as num).toInt()),
          options: $checkedConvert(
            'options',
            (v) => (v as Map<String, dynamic>).map(
              (k, e) => MapEntry(k, e as Object),
            ),
          ),
          price: $checkedConvert(
            'price',
            (v) => Money.fromJson(v as Map<String, dynamic>),
          ),
          reserved: $checkedConvert('reserved', (v) => (v as num).toInt()),
          sku: $checkedConvert('sku', (v) => v as String),
        );
        return val;
      },
      fieldKeyMap: const {'isActive': 'is_active', 'onHand': 'on_hand'},
    );

Map<String, dynamic> _$AdminVariantToJson(AdminVariant instance) =>
    <String, dynamic>{
      'available': instance.available,
      'id': instance.id,
      'is_active': instance.isActive,
      'name': instance.name,
      'on_hand': instance.onHand,
      'options': instance.options,
      'price': instance.price.toJson(),
      'reserved': instance.reserved,
      'sku': instance.sku,
    };
