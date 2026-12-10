// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'product_detail.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ProductDetailCWProxy {
  ProductDetail badges(List<ProductDetailBadgesEnum> badges);

  ProductDetail category(CategoryRef? category);

  ProductDetail description(String? description);

  ProductDetail gst(ProductGst gst);

  ProductDetail id(String id);

  ProductDetail images(List<ProductImageOut> images);

  ProductDetail inStock(bool inStock);

  ProductDetail shortNote(String? shortNote);

  ProductDetail slug(String slug);

  ProductDetail specs(List<ProductSpec> specs);

  ProductDetail tags(List<String> tags);

  ProductDetail title(String title);

  ProductDetail unitLabel(String unitLabel);

  ProductDetail variants(List<VariantDetail> variants);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductDetail(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductDetail(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductDetail call({
    List<ProductDetailBadgesEnum> badges,
    CategoryRef? category,
    String? description,
    ProductGst gst,
    String id,
    List<ProductImageOut> images,
    bool inStock,
    String? shortNote,
    String slug,
    List<ProductSpec> specs,
    List<String> tags,
    String title,
    String unitLabel,
    List<VariantDetail> variants,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfProductDetail.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfProductDetail.copyWith.fieldName(...)`
class _$ProductDetailCWProxyImpl implements _$ProductDetailCWProxy {
  const _$ProductDetailCWProxyImpl(this._value);

  final ProductDetail _value;

  @override
  ProductDetail badges(List<ProductDetailBadgesEnum> badges) =>
      this(badges: badges);

  @override
  ProductDetail category(CategoryRef? category) => this(category: category);

  @override
  ProductDetail description(String? description) =>
      this(description: description);

  @override
  ProductDetail gst(ProductGst gst) => this(gst: gst);

  @override
  ProductDetail id(String id) => this(id: id);

  @override
  ProductDetail images(List<ProductImageOut> images) => this(images: images);

  @override
  ProductDetail inStock(bool inStock) => this(inStock: inStock);

  @override
  ProductDetail shortNote(String? shortNote) => this(shortNote: shortNote);

  @override
  ProductDetail slug(String slug) => this(slug: slug);

  @override
  ProductDetail specs(List<ProductSpec> specs) => this(specs: specs);

  @override
  ProductDetail tags(List<String> tags) => this(tags: tags);

  @override
  ProductDetail title(String title) => this(title: title);

  @override
  ProductDetail unitLabel(String unitLabel) => this(unitLabel: unitLabel);

  @override
  ProductDetail variants(List<VariantDetail> variants) =>
      this(variants: variants);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductDetail(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductDetail(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductDetail call({
    Object? badges = const $CopyWithPlaceholder(),
    Object? category = const $CopyWithPlaceholder(),
    Object? description = const $CopyWithPlaceholder(),
    Object? gst = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? images = const $CopyWithPlaceholder(),
    Object? inStock = const $CopyWithPlaceholder(),
    Object? shortNote = const $CopyWithPlaceholder(),
    Object? slug = const $CopyWithPlaceholder(),
    Object? specs = const $CopyWithPlaceholder(),
    Object? tags = const $CopyWithPlaceholder(),
    Object? title = const $CopyWithPlaceholder(),
    Object? unitLabel = const $CopyWithPlaceholder(),
    Object? variants = const $CopyWithPlaceholder(),
  }) {
    return ProductDetail(
      badges: badges == const $CopyWithPlaceholder()
          ? _value.badges
          // ignore: cast_nullable_to_non_nullable
          : badges as List<ProductDetailBadgesEnum>,
      category: category == const $CopyWithPlaceholder()
          ? _value.category
          // ignore: cast_nullable_to_non_nullable
          : category as CategoryRef?,
      description: description == const $CopyWithPlaceholder()
          ? _value.description
          // ignore: cast_nullable_to_non_nullable
          : description as String?,
      gst: gst == const $CopyWithPlaceholder()
          ? _value.gst
          // ignore: cast_nullable_to_non_nullable
          : gst as ProductGst,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      images: images == const $CopyWithPlaceholder()
          ? _value.images
          // ignore: cast_nullable_to_non_nullable
          : images as List<ProductImageOut>,
      inStock: inStock == const $CopyWithPlaceholder()
          ? _value.inStock
          // ignore: cast_nullable_to_non_nullable
          : inStock as bool,
      shortNote: shortNote == const $CopyWithPlaceholder()
          ? _value.shortNote
          // ignore: cast_nullable_to_non_nullable
          : shortNote as String?,
      slug: slug == const $CopyWithPlaceholder()
          ? _value.slug
          // ignore: cast_nullable_to_non_nullable
          : slug as String,
      specs: specs == const $CopyWithPlaceholder()
          ? _value.specs
          // ignore: cast_nullable_to_non_nullable
          : specs as List<ProductSpec>,
      tags: tags == const $CopyWithPlaceholder()
          ? _value.tags
          // ignore: cast_nullable_to_non_nullable
          : tags as List<String>,
      title: title == const $CopyWithPlaceholder()
          ? _value.title
          // ignore: cast_nullable_to_non_nullable
          : title as String,
      unitLabel: unitLabel == const $CopyWithPlaceholder()
          ? _value.unitLabel
          // ignore: cast_nullable_to_non_nullable
          : unitLabel as String,
      variants: variants == const $CopyWithPlaceholder()
          ? _value.variants
          // ignore: cast_nullable_to_non_nullable
          : variants as List<VariantDetail>,
    );
  }
}

extension $ProductDetailCopyWith on ProductDetail {
  /// Returns a callable class that can be used as follows: `instanceOfProductDetail.copyWith(...)` or like so:`instanceOfProductDetail.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ProductDetailCWProxy get copyWith => _$ProductDetailCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ProductDetail _$ProductDetailFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'ProductDetail',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'badges',
            'category',
            'description',
            'gst',
            'id',
            'images',
            'in_stock',
            'short_note',
            'slug',
            'specs',
            'tags',
            'title',
            'unit_label',
            'variants',
          ],
        );
        final val = ProductDetail(
          badges: $checkedConvert(
            'badges',
            (v) => (v as List<dynamic>)
                .map((e) => $enumDecode(_$ProductDetailBadgesEnumEnumMap, e))
                .toList(),
          ),
          category: $checkedConvert(
            'category',
            (v) => v == null
                ? null
                : CategoryRef.fromJson(v as Map<String, dynamic>),
          ),
          description: $checkedConvert('description', (v) => v as String?),
          gst: $checkedConvert(
            'gst',
            (v) => ProductGst.fromJson(v as Map<String, dynamic>),
          ),
          id: $checkedConvert('id', (v) => v as String),
          images: $checkedConvert(
            'images',
            (v) => (v as List<dynamic>)
                .map((e) => ProductImageOut.fromJson(e as Map<String, dynamic>))
                .toList(),
          ),
          inStock: $checkedConvert('in_stock', (v) => v as bool),
          shortNote: $checkedConvert('short_note', (v) => v as String?),
          slug: $checkedConvert('slug', (v) => v as String),
          specs: $checkedConvert(
            'specs',
            (v) => (v as List<dynamic>)
                .map((e) => ProductSpec.fromJson(e as Map<String, dynamic>))
                .toList(),
          ),
          tags: $checkedConvert(
            'tags',
            (v) => (v as List<dynamic>).map((e) => e as String).toList(),
          ),
          title: $checkedConvert('title', (v) => v as String),
          unitLabel: $checkedConvert('unit_label', (v) => v as String),
          variants: $checkedConvert(
            'variants',
            (v) => (v as List<dynamic>)
                .map((e) => VariantDetail.fromJson(e as Map<String, dynamic>))
                .toList(),
          ),
        );
        return val;
      },
      fieldKeyMap: const {
        'inStock': 'in_stock',
        'shortNote': 'short_note',
        'unitLabel': 'unit_label',
      },
    );

Map<String, dynamic> _$ProductDetailToJson(ProductDetail instance) =>
    <String, dynamic>{
      'badges': instance.badges
          .map((e) => _$ProductDetailBadgesEnumEnumMap[e]!)
          .toList(),
      'category': instance.category?.toJson(),
      'description': instance.description,
      'gst': instance.gst.toJson(),
      'id': instance.id,
      'images': instance.images.map((e) => e.toJson()).toList(),
      'in_stock': instance.inStock,
      'short_note': instance.shortNote,
      'slug': instance.slug,
      'specs': instance.specs.map((e) => e.toJson()).toList(),
      'tags': instance.tags,
      'title': instance.title,
      'unit_label': instance.unitLabel,
      'variants': instance.variants.map((e) => e.toJson()).toList(),
    };

const _$ProductDetailBadgesEnumEnumMap = {
  ProductDetailBadgesEnum.organic: 'organic',
  ProductDetailBadgesEnum.bestSeller: 'best_seller',
  ProductDetailBadgesEnum.bulkSave: 'bulk_save',
  ProductDetailBadgesEnum.newArrival: 'new_arrival',
};
