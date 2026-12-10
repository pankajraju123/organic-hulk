// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'product_image_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ProductImageOutCWProxy {
  ProductImageOut alt(String alt);

  ProductImageOut height(int height);

  ProductImageOut url(String url);

  ProductImageOut width(int width);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductImageOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductImageOut(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductImageOut call({String alt, int height, String url, int width});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfProductImageOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfProductImageOut.copyWith.fieldName(...)`
class _$ProductImageOutCWProxyImpl implements _$ProductImageOutCWProxy {
  const _$ProductImageOutCWProxyImpl(this._value);

  final ProductImageOut _value;

  @override
  ProductImageOut alt(String alt) => this(alt: alt);

  @override
  ProductImageOut height(int height) => this(height: height);

  @override
  ProductImageOut url(String url) => this(url: url);

  @override
  ProductImageOut width(int width) => this(width: width);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductImageOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductImageOut(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductImageOut call({
    Object? alt = const $CopyWithPlaceholder(),
    Object? height = const $CopyWithPlaceholder(),
    Object? url = const $CopyWithPlaceholder(),
    Object? width = const $CopyWithPlaceholder(),
  }) {
    return ProductImageOut(
      alt: alt == const $CopyWithPlaceholder()
          ? _value.alt
          // ignore: cast_nullable_to_non_nullable
          : alt as String,
      height: height == const $CopyWithPlaceholder()
          ? _value.height
          // ignore: cast_nullable_to_non_nullable
          : height as int,
      url: url == const $CopyWithPlaceholder()
          ? _value.url
          // ignore: cast_nullable_to_non_nullable
          : url as String,
      width: width == const $CopyWithPlaceholder()
          ? _value.width
          // ignore: cast_nullable_to_non_nullable
          : width as int,
    );
  }
}

extension $ProductImageOutCopyWith on ProductImageOut {
  /// Returns a callable class that can be used as follows: `instanceOfProductImageOut.copyWith(...)` or like so:`instanceOfProductImageOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ProductImageOutCWProxy get copyWith => _$ProductImageOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ProductImageOut _$ProductImageOutFromJson(Map<String, dynamic> json) =>
    $checkedCreate('ProductImageOut', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['alt', 'height', 'url', 'width']);
      final val = ProductImageOut(
        alt: $checkedConvert('alt', (v) => v as String),
        height: $checkedConvert('height', (v) => (v as num).toInt()),
        url: $checkedConvert('url', (v) => v as String),
        width: $checkedConvert('width', (v) => (v as num).toInt()),
      );
      return val;
    });

Map<String, dynamic> _$ProductImageOutToJson(ProductImageOut instance) =>
    <String, dynamic>{
      'alt': instance.alt,
      'height': instance.height,
      'url': instance.url,
      'width': instance.width,
    };
