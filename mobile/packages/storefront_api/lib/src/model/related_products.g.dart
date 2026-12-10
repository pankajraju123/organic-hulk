// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'related_products.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$RelatedProductsCWProxy {
  RelatedProducts data(List<ProductListItem> data);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `RelatedProducts(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// RelatedProducts(...).copyWith(id: 12, name: "My name")
  /// ````
  RelatedProducts call({List<ProductListItem> data});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfRelatedProducts.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfRelatedProducts.copyWith.fieldName(...)`
class _$RelatedProductsCWProxyImpl implements _$RelatedProductsCWProxy {
  const _$RelatedProductsCWProxyImpl(this._value);

  final RelatedProducts _value;

  @override
  RelatedProducts data(List<ProductListItem> data) => this(data: data);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `RelatedProducts(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// RelatedProducts(...).copyWith(id: 12, name: "My name")
  /// ````
  RelatedProducts call({Object? data = const $CopyWithPlaceholder()}) {
    return RelatedProducts(
      data: data == const $CopyWithPlaceholder()
          ? _value.data
          // ignore: cast_nullable_to_non_nullable
          : data as List<ProductListItem>,
    );
  }
}

extension $RelatedProductsCopyWith on RelatedProducts {
  /// Returns a callable class that can be used as follows: `instanceOfRelatedProducts.copyWith(...)` or like so:`instanceOfRelatedProducts.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$RelatedProductsCWProxy get copyWith => _$RelatedProductsCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

RelatedProducts _$RelatedProductsFromJson(Map<String, dynamic> json) =>
    $checkedCreate('RelatedProducts', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['data']);
      final val = RelatedProducts(
        data: $checkedConvert(
          'data',
          (v) => (v as List<dynamic>)
              .map((e) => ProductListItem.fromJson(e as Map<String, dynamic>))
              .toList(),
        ),
      );
      return val;
    });

Map<String, dynamic> _$RelatedProductsToJson(RelatedProducts instance) =>
    <String, dynamic>{'data': instance.data.map((e) => e.toJson()).toList()};
