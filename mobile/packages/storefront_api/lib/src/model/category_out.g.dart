// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'category_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$CategoryOutCWProxy {
  CategoryOut description(String? description);

  CategoryOut name(String name);

  CategoryOut productCount(int productCount);

  CategoryOut slug(String slug);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CategoryOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CategoryOut(...).copyWith(id: 12, name: "My name")
  /// ````
  CategoryOut call({
    String? description,
    String name,
    int productCount,
    String slug,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfCategoryOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfCategoryOut.copyWith.fieldName(...)`
class _$CategoryOutCWProxyImpl implements _$CategoryOutCWProxy {
  const _$CategoryOutCWProxyImpl(this._value);

  final CategoryOut _value;

  @override
  CategoryOut description(String? description) =>
      this(description: description);

  @override
  CategoryOut name(String name) => this(name: name);

  @override
  CategoryOut productCount(int productCount) =>
      this(productCount: productCount);

  @override
  CategoryOut slug(String slug) => this(slug: slug);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CategoryOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CategoryOut(...).copyWith(id: 12, name: "My name")
  /// ````
  CategoryOut call({
    Object? description = const $CopyWithPlaceholder(),
    Object? name = const $CopyWithPlaceholder(),
    Object? productCount = const $CopyWithPlaceholder(),
    Object? slug = const $CopyWithPlaceholder(),
  }) {
    return CategoryOut(
      description: description == const $CopyWithPlaceholder()
          ? _value.description
          // ignore: cast_nullable_to_non_nullable
          : description as String?,
      name: name == const $CopyWithPlaceholder()
          ? _value.name
          // ignore: cast_nullable_to_non_nullable
          : name as String,
      productCount: productCount == const $CopyWithPlaceholder()
          ? _value.productCount
          // ignore: cast_nullable_to_non_nullable
          : productCount as int,
      slug: slug == const $CopyWithPlaceholder()
          ? _value.slug
          // ignore: cast_nullable_to_non_nullable
          : slug as String,
    );
  }
}

extension $CategoryOutCopyWith on CategoryOut {
  /// Returns a callable class that can be used as follows: `instanceOfCategoryOut.copyWith(...)` or like so:`instanceOfCategoryOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$CategoryOutCWProxy get copyWith => _$CategoryOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

CategoryOut _$CategoryOutFromJson(Map<String, dynamic> json) => $checkedCreate(
  'CategoryOut',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const ['description', 'name', 'product_count', 'slug'],
    );
    final val = CategoryOut(
      description: $checkedConvert('description', (v) => v as String?),
      name: $checkedConvert('name', (v) => v as String),
      productCount: $checkedConvert('product_count', (v) => (v as num).toInt()),
      slug: $checkedConvert('slug', (v) => v as String),
    );
    return val;
  },
  fieldKeyMap: const {'productCount': 'product_count'},
);

Map<String, dynamic> _$CategoryOutToJson(CategoryOut instance) =>
    <String, dynamic>{
      'description': instance.description,
      'name': instance.name,
      'product_count': instance.productCount,
      'slug': instance.slug,
    };
