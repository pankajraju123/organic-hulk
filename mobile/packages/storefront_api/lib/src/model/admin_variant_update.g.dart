// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_variant_update.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminVariantUpdateCWProxy {
  AdminVariantUpdate isActive(bool? isActive);

  AdminVariantUpdate name(String? name);

  AdminVariantUpdate options(Map<String, String>? options);

  AdminVariantUpdate priceAmount(int? priceAmount);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminVariantUpdate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminVariantUpdate(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminVariantUpdate call({
    bool? isActive,
    String? name,
    Map<String, String>? options,
    int? priceAmount,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminVariantUpdate.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminVariantUpdate.copyWith.fieldName(...)`
class _$AdminVariantUpdateCWProxyImpl implements _$AdminVariantUpdateCWProxy {
  const _$AdminVariantUpdateCWProxyImpl(this._value);

  final AdminVariantUpdate _value;

  @override
  AdminVariantUpdate isActive(bool? isActive) => this(isActive: isActive);

  @override
  AdminVariantUpdate name(String? name) => this(name: name);

  @override
  AdminVariantUpdate options(Map<String, String>? options) =>
      this(options: options);

  @override
  AdminVariantUpdate priceAmount(int? priceAmount) =>
      this(priceAmount: priceAmount);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminVariantUpdate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminVariantUpdate(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminVariantUpdate call({
    Object? isActive = const $CopyWithPlaceholder(),
    Object? name = const $CopyWithPlaceholder(),
    Object? options = const $CopyWithPlaceholder(),
    Object? priceAmount = const $CopyWithPlaceholder(),
  }) {
    return AdminVariantUpdate(
      isActive: isActive == const $CopyWithPlaceholder()
          ? _value.isActive
          // ignore: cast_nullable_to_non_nullable
          : isActive as bool?,
      name: name == const $CopyWithPlaceholder()
          ? _value.name
          // ignore: cast_nullable_to_non_nullable
          : name as String?,
      options: options == const $CopyWithPlaceholder()
          ? _value.options
          // ignore: cast_nullable_to_non_nullable
          : options as Map<String, String>?,
      priceAmount: priceAmount == const $CopyWithPlaceholder()
          ? _value.priceAmount
          // ignore: cast_nullable_to_non_nullable
          : priceAmount as int?,
    );
  }
}

extension $AdminVariantUpdateCopyWith on AdminVariantUpdate {
  /// Returns a callable class that can be used as follows: `instanceOfAdminVariantUpdate.copyWith(...)` or like so:`instanceOfAdminVariantUpdate.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminVariantUpdateCWProxy get copyWith =>
      _$AdminVariantUpdateCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminVariantUpdate _$AdminVariantUpdateFromJson(
  Map<String, dynamic> json,
) => $checkedCreate(
  'AdminVariantUpdate',
  json,
  ($checkedConvert) {
    final val = AdminVariantUpdate(
      isActive: $checkedConvert('is_active', (v) => v as bool?),
      name: $checkedConvert('name', (v) => v as String?),
      options: $checkedConvert(
        'options',
        (v) => (v as Map<String, dynamic>?)?.map(
          (k, e) => MapEntry(k, e as String),
        ),
      ),
      priceAmount: $checkedConvert('price_amount', (v) => (v as num?)?.toInt()),
    );
    return val;
  },
  fieldKeyMap: const {'isActive': 'is_active', 'priceAmount': 'price_amount'},
);

Map<String, dynamic> _$AdminVariantUpdateToJson(AdminVariantUpdate instance) =>
    <String, dynamic>{
      'is_active': ?instance.isActive,
      'name': ?instance.name,
      'options': ?instance.options,
      'price_amount': ?instance.priceAmount,
    };
