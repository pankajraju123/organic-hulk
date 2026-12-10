// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'product_list.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ProductListCWProxy {
  ProductList data(List<ProductListItem> data);

  ProductList nextCursor(String? nextCursor);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductList(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductList call({List<ProductListItem> data, String? nextCursor});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfProductList.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfProductList.copyWith.fieldName(...)`
class _$ProductListCWProxyImpl implements _$ProductListCWProxy {
  const _$ProductListCWProxyImpl(this._value);

  final ProductList _value;

  @override
  ProductList data(List<ProductListItem> data) => this(data: data);

  @override
  ProductList nextCursor(String? nextCursor) => this(nextCursor: nextCursor);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductList(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductList call({
    Object? data = const $CopyWithPlaceholder(),
    Object? nextCursor = const $CopyWithPlaceholder(),
  }) {
    return ProductList(
      data: data == const $CopyWithPlaceholder()
          ? _value.data
          // ignore: cast_nullable_to_non_nullable
          : data as List<ProductListItem>,
      nextCursor: nextCursor == const $CopyWithPlaceholder()
          ? _value.nextCursor
          // ignore: cast_nullable_to_non_nullable
          : nextCursor as String?,
    );
  }
}

extension $ProductListCopyWith on ProductList {
  /// Returns a callable class that can be used as follows: `instanceOfProductList.copyWith(...)` or like so:`instanceOfProductList.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ProductListCWProxy get copyWith => _$ProductListCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ProductList _$ProductListFromJson(Map<String, dynamic> json) =>
    $checkedCreate('ProductList', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['data', 'next_cursor']);
      final val = ProductList(
        data: $checkedConvert(
          'data',
          (v) => (v as List<dynamic>)
              .map((e) => ProductListItem.fromJson(e as Map<String, dynamic>))
              .toList(),
        ),
        nextCursor: $checkedConvert('next_cursor', (v) => v as String?),
      );
      return val;
    }, fieldKeyMap: const {'nextCursor': 'next_cursor'});

Map<String, dynamic> _$ProductListToJson(ProductList instance) =>
    <String, dynamic>{
      'data': instance.data.map((e) => e.toJson()).toList(),
      'next_cursor': instance.nextCursor,
    };
