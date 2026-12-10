// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'default_variant.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$DefaultVariantCWProxy {
  DefaultVariant availableQuantity(int availableQuantity);

  DefaultVariant id(String id);

  DefaultVariant inStock(bool inStock);

  DefaultVariant name(String name);

  DefaultVariant price(Money price);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `DefaultVariant(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// DefaultVariant(...).copyWith(id: 12, name: "My name")
  /// ````
  DefaultVariant call({
    int availableQuantity,
    String id,
    bool inStock,
    String name,
    Money price,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfDefaultVariant.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfDefaultVariant.copyWith.fieldName(...)`
class _$DefaultVariantCWProxyImpl implements _$DefaultVariantCWProxy {
  const _$DefaultVariantCWProxyImpl(this._value);

  final DefaultVariant _value;

  @override
  DefaultVariant availableQuantity(int availableQuantity) =>
      this(availableQuantity: availableQuantity);

  @override
  DefaultVariant id(String id) => this(id: id);

  @override
  DefaultVariant inStock(bool inStock) => this(inStock: inStock);

  @override
  DefaultVariant name(String name) => this(name: name);

  @override
  DefaultVariant price(Money price) => this(price: price);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `DefaultVariant(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// DefaultVariant(...).copyWith(id: 12, name: "My name")
  /// ````
  DefaultVariant call({
    Object? availableQuantity = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? inStock = const $CopyWithPlaceholder(),
    Object? name = const $CopyWithPlaceholder(),
    Object? price = const $CopyWithPlaceholder(),
  }) {
    return DefaultVariant(
      availableQuantity: availableQuantity == const $CopyWithPlaceholder()
          ? _value.availableQuantity
          // ignore: cast_nullable_to_non_nullable
          : availableQuantity as int,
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
      price: price == const $CopyWithPlaceholder()
          ? _value.price
          // ignore: cast_nullable_to_non_nullable
          : price as Money,
    );
  }
}

extension $DefaultVariantCopyWith on DefaultVariant {
  /// Returns a callable class that can be used as follows: `instanceOfDefaultVariant.copyWith(...)` or like so:`instanceOfDefaultVariant.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$DefaultVariantCWProxy get copyWith => _$DefaultVariantCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

DefaultVariant _$DefaultVariantFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'DefaultVariant',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'available_quantity',
            'id',
            'in_stock',
            'name',
            'price',
          ],
        );
        final val = DefaultVariant(
          availableQuantity: $checkedConvert(
            'available_quantity',
            (v) => (v as num).toInt(),
          ),
          id: $checkedConvert('id', (v) => v as String),
          inStock: $checkedConvert('in_stock', (v) => v as bool),
          name: $checkedConvert('name', (v) => v as String),
          price: $checkedConvert(
            'price',
            (v) => Money.fromJson(v as Map<String, dynamic>),
          ),
        );
        return val;
      },
      fieldKeyMap: const {
        'availableQuantity': 'available_quantity',
        'inStock': 'in_stock',
      },
    );

Map<String, dynamic> _$DefaultVariantToJson(DefaultVariant instance) =>
    <String, dynamic>{
      'available_quantity': instance.availableQuantity,
      'id': instance.id,
      'in_stock': instance.inStock,
      'name': instance.name,
      'price': instance.price.toJson(),
    };
