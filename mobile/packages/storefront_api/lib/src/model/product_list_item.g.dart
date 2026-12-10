// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'product_list_item.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ProductListItemCWProxy {
  ProductListItem badges(List<ProductListItemBadgesEnum> badges);

  ProductListItem category(CategoryRef? category);

  ProductListItem defaultVariant(DefaultVariant defaultVariant);

  ProductListItem id(String id);

  ProductListItem image(ProductImageOut? image);

  ProductListItem inStock(bool inStock);

  ProductListItem maxPrice(Money maxPrice);

  ProductListItem minPrice(Money minPrice);

  ProductListItem shortNote(String? shortNote);

  ProductListItem slug(String slug);

  ProductListItem title(String title);

  ProductListItem unitLabel(String unitLabel);

  ProductListItem variantCount(int variantCount);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductListItem(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductListItem(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductListItem call({
    List<ProductListItemBadgesEnum> badges,
    CategoryRef? category,
    DefaultVariant defaultVariant,
    String id,
    ProductImageOut? image,
    bool inStock,
    Money maxPrice,
    Money minPrice,
    String? shortNote,
    String slug,
    String title,
    String unitLabel,
    int variantCount,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfProductListItem.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfProductListItem.copyWith.fieldName(...)`
class _$ProductListItemCWProxyImpl implements _$ProductListItemCWProxy {
  const _$ProductListItemCWProxyImpl(this._value);

  final ProductListItem _value;

  @override
  ProductListItem badges(List<ProductListItemBadgesEnum> badges) =>
      this(badges: badges);

  @override
  ProductListItem category(CategoryRef? category) => this(category: category);

  @override
  ProductListItem defaultVariant(DefaultVariant defaultVariant) =>
      this(defaultVariant: defaultVariant);

  @override
  ProductListItem id(String id) => this(id: id);

  @override
  ProductListItem image(ProductImageOut? image) => this(image: image);

  @override
  ProductListItem inStock(bool inStock) => this(inStock: inStock);

  @override
  ProductListItem maxPrice(Money maxPrice) => this(maxPrice: maxPrice);

  @override
  ProductListItem minPrice(Money minPrice) => this(minPrice: minPrice);

  @override
  ProductListItem shortNote(String? shortNote) => this(shortNote: shortNote);

  @override
  ProductListItem slug(String slug) => this(slug: slug);

  @override
  ProductListItem title(String title) => this(title: title);

  @override
  ProductListItem unitLabel(String unitLabel) => this(unitLabel: unitLabel);

  @override
  ProductListItem variantCount(int variantCount) =>
      this(variantCount: variantCount);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ProductListItem(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ProductListItem(...).copyWith(id: 12, name: "My name")
  /// ````
  ProductListItem call({
    Object? badges = const $CopyWithPlaceholder(),
    Object? category = const $CopyWithPlaceholder(),
    Object? defaultVariant = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? image = const $CopyWithPlaceholder(),
    Object? inStock = const $CopyWithPlaceholder(),
    Object? maxPrice = const $CopyWithPlaceholder(),
    Object? minPrice = const $CopyWithPlaceholder(),
    Object? shortNote = const $CopyWithPlaceholder(),
    Object? slug = const $CopyWithPlaceholder(),
    Object? title = const $CopyWithPlaceholder(),
    Object? unitLabel = const $CopyWithPlaceholder(),
    Object? variantCount = const $CopyWithPlaceholder(),
  }) {
    return ProductListItem(
      badges: badges == const $CopyWithPlaceholder()
          ? _value.badges
          // ignore: cast_nullable_to_non_nullable
          : badges as List<ProductListItemBadgesEnum>,
      category: category == const $CopyWithPlaceholder()
          ? _value.category
          // ignore: cast_nullable_to_non_nullable
          : category as CategoryRef?,
      defaultVariant: defaultVariant == const $CopyWithPlaceholder()
          ? _value.defaultVariant
          // ignore: cast_nullable_to_non_nullable
          : defaultVariant as DefaultVariant,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      image: image == const $CopyWithPlaceholder()
          ? _value.image
          // ignore: cast_nullable_to_non_nullable
          : image as ProductImageOut?,
      inStock: inStock == const $CopyWithPlaceholder()
          ? _value.inStock
          // ignore: cast_nullable_to_non_nullable
          : inStock as bool,
      maxPrice: maxPrice == const $CopyWithPlaceholder()
          ? _value.maxPrice
          // ignore: cast_nullable_to_non_nullable
          : maxPrice as Money,
      minPrice: minPrice == const $CopyWithPlaceholder()
          ? _value.minPrice
          // ignore: cast_nullable_to_non_nullable
          : minPrice as Money,
      shortNote: shortNote == const $CopyWithPlaceholder()
          ? _value.shortNote
          // ignore: cast_nullable_to_non_nullable
          : shortNote as String?,
      slug: slug == const $CopyWithPlaceholder()
          ? _value.slug
          // ignore: cast_nullable_to_non_nullable
          : slug as String,
      title: title == const $CopyWithPlaceholder()
          ? _value.title
          // ignore: cast_nullable_to_non_nullable
          : title as String,
      unitLabel: unitLabel == const $CopyWithPlaceholder()
          ? _value.unitLabel
          // ignore: cast_nullable_to_non_nullable
          : unitLabel as String,
      variantCount: variantCount == const $CopyWithPlaceholder()
          ? _value.variantCount
          // ignore: cast_nullable_to_non_nullable
          : variantCount as int,
    );
  }
}

extension $ProductListItemCopyWith on ProductListItem {
  /// Returns a callable class that can be used as follows: `instanceOfProductListItem.copyWith(...)` or like so:`instanceOfProductListItem.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ProductListItemCWProxy get copyWith => _$ProductListItemCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ProductListItem _$ProductListItemFromJson(
  Map<String, dynamic> json,
) => $checkedCreate(
  'ProductListItem',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'badges',
        'category',
        'default_variant',
        'id',
        'image',
        'in_stock',
        'max_price',
        'min_price',
        'short_note',
        'slug',
        'title',
        'unit_label',
        'variant_count',
      ],
    );
    final val = ProductListItem(
      badges: $checkedConvert(
        'badges',
        (v) => (v as List<dynamic>)
            .map((e) => $enumDecode(_$ProductListItemBadgesEnumEnumMap, e))
            .toList(),
      ),
      category: $checkedConvert(
        'category',
        (v) =>
            v == null ? null : CategoryRef.fromJson(v as Map<String, dynamic>),
      ),
      defaultVariant: $checkedConvert(
        'default_variant',
        (v) => DefaultVariant.fromJson(v as Map<String, dynamic>),
      ),
      id: $checkedConvert('id', (v) => v as String),
      image: $checkedConvert(
        'image',
        (v) => v == null
            ? null
            : ProductImageOut.fromJson(v as Map<String, dynamic>),
      ),
      inStock: $checkedConvert('in_stock', (v) => v as bool),
      maxPrice: $checkedConvert(
        'max_price',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      minPrice: $checkedConvert(
        'min_price',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      shortNote: $checkedConvert('short_note', (v) => v as String?),
      slug: $checkedConvert('slug', (v) => v as String),
      title: $checkedConvert('title', (v) => v as String),
      unitLabel: $checkedConvert('unit_label', (v) => v as String),
      variantCount: $checkedConvert('variant_count', (v) => (v as num).toInt()),
    );
    return val;
  },
  fieldKeyMap: const {
    'defaultVariant': 'default_variant',
    'inStock': 'in_stock',
    'maxPrice': 'max_price',
    'minPrice': 'min_price',
    'shortNote': 'short_note',
    'unitLabel': 'unit_label',
    'variantCount': 'variant_count',
  },
);

Map<String, dynamic> _$ProductListItemToJson(ProductListItem instance) =>
    <String, dynamic>{
      'badges': instance.badges
          .map((e) => _$ProductListItemBadgesEnumEnumMap[e]!)
          .toList(),
      'category': instance.category?.toJson(),
      'default_variant': instance.defaultVariant.toJson(),
      'id': instance.id,
      'image': instance.image?.toJson(),
      'in_stock': instance.inStock,
      'max_price': instance.maxPrice.toJson(),
      'min_price': instance.minPrice.toJson(),
      'short_note': instance.shortNote,
      'slug': instance.slug,
      'title': instance.title,
      'unit_label': instance.unitLabel,
      'variant_count': instance.variantCount,
    };

const _$ProductListItemBadgesEnumEnumMap = {
  ProductListItemBadgesEnum.organic: 'organic',
  ProductListItemBadgesEnum.bestSeller: 'best_seller',
  ProductListItemBadgesEnum.bulkSave: 'bulk_save',
  ProductListItemBadgesEnum.newArrival: 'new_arrival',
};
