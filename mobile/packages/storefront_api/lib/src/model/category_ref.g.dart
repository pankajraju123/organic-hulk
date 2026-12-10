// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'category_ref.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$CategoryRefCWProxy {
  CategoryRef name(String name);

  CategoryRef slug(String slug);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CategoryRef(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CategoryRef(...).copyWith(id: 12, name: "My name")
  /// ````
  CategoryRef call({String name, String slug});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfCategoryRef.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfCategoryRef.copyWith.fieldName(...)`
class _$CategoryRefCWProxyImpl implements _$CategoryRefCWProxy {
  const _$CategoryRefCWProxyImpl(this._value);

  final CategoryRef _value;

  @override
  CategoryRef name(String name) => this(name: name);

  @override
  CategoryRef slug(String slug) => this(slug: slug);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `CategoryRef(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// CategoryRef(...).copyWith(id: 12, name: "My name")
  /// ````
  CategoryRef call({
    Object? name = const $CopyWithPlaceholder(),
    Object? slug = const $CopyWithPlaceholder(),
  }) {
    return CategoryRef(
      name: name == const $CopyWithPlaceholder()
          ? _value.name
          // ignore: cast_nullable_to_non_nullable
          : name as String,
      slug: slug == const $CopyWithPlaceholder()
          ? _value.slug
          // ignore: cast_nullable_to_non_nullable
          : slug as String,
    );
  }
}

extension $CategoryRefCopyWith on CategoryRef {
  /// Returns a callable class that can be used as follows: `instanceOfCategoryRef.copyWith(...)` or like so:`instanceOfCategoryRef.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$CategoryRefCWProxy get copyWith => _$CategoryRefCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

CategoryRef _$CategoryRefFromJson(Map<String, dynamic> json) =>
    $checkedCreate('CategoryRef', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['name', 'slug']);
      final val = CategoryRef(
        name: $checkedConvert('name', (v) => v as String),
        slug: $checkedConvert('slug', (v) => v as String),
      );
      return val;
    });

Map<String, dynamic> _$CategoryRefToJson(CategoryRef instance) =>
    <String, dynamic>{'name': instance.name, 'slug': instance.slug};
