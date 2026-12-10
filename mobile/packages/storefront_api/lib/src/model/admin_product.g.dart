// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_product.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminProductCWProxy {
  AdminProduct badges(List<AdminProductBadgesEnum> badges);

  AdminProduct category(CategoryRef? category);

  AdminProduct createdAt(DateTime createdAt);

  AdminProduct description(String? description);

  AdminProduct featuredRank(int featuredRank);

  AdminProduct gstRateAboveSlabBps(int? gstRateAboveSlabBps);

  AdminProduct gstRateBps(int gstRateBps);

  AdminProduct gstSlabThresholdAmount(int? gstSlabThresholdAmount);

  AdminProduct hsnCode(String? hsnCode);

  AdminProduct id(String id);

  AdminProduct images(List<ProductImageOut> images);

  AdminProduct shortNote(String? shortNote);

  AdminProduct slug(String slug);

  AdminProduct specs(List<ProductSpec> specs);

  AdminProduct status(AdminProductStatusEnum status);

  AdminProduct tags(List<String> tags);

  AdminProduct title(String title);

  AdminProduct unitLabel(String unitLabel);

  AdminProduct updatedAt(DateTime updatedAt);

  AdminProduct variants(List<AdminVariant> variants);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminProduct(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminProduct(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminProduct call({
    List<AdminProductBadgesEnum> badges,
    CategoryRef? category,
    DateTime createdAt,
    String? description,
    int featuredRank,
    int? gstRateAboveSlabBps,
    int gstRateBps,
    int? gstSlabThresholdAmount,
    String? hsnCode,
    String id,
    List<ProductImageOut> images,
    String? shortNote,
    String slug,
    List<ProductSpec> specs,
    AdminProductStatusEnum status,
    List<String> tags,
    String title,
    String unitLabel,
    DateTime updatedAt,
    List<AdminVariant> variants,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminProduct.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminProduct.copyWith.fieldName(...)`
class _$AdminProductCWProxyImpl implements _$AdminProductCWProxy {
  const _$AdminProductCWProxyImpl(this._value);

  final AdminProduct _value;

  @override
  AdminProduct badges(List<AdminProductBadgesEnum> badges) =>
      this(badges: badges);

  @override
  AdminProduct category(CategoryRef? category) => this(category: category);

  @override
  AdminProduct createdAt(DateTime createdAt) => this(createdAt: createdAt);

  @override
  AdminProduct description(String? description) =>
      this(description: description);

  @override
  AdminProduct featuredRank(int featuredRank) =>
      this(featuredRank: featuredRank);

  @override
  AdminProduct gstRateAboveSlabBps(int? gstRateAboveSlabBps) =>
      this(gstRateAboveSlabBps: gstRateAboveSlabBps);

  @override
  AdminProduct gstRateBps(int gstRateBps) => this(gstRateBps: gstRateBps);

  @override
  AdminProduct gstSlabThresholdAmount(int? gstSlabThresholdAmount) =>
      this(gstSlabThresholdAmount: gstSlabThresholdAmount);

  @override
  AdminProduct hsnCode(String? hsnCode) => this(hsnCode: hsnCode);

  @override
  AdminProduct id(String id) => this(id: id);

  @override
  AdminProduct images(List<ProductImageOut> images) => this(images: images);

  @override
  AdminProduct shortNote(String? shortNote) => this(shortNote: shortNote);

  @override
  AdminProduct slug(String slug) => this(slug: slug);

  @override
  AdminProduct specs(List<ProductSpec> specs) => this(specs: specs);

  @override
  AdminProduct status(AdminProductStatusEnum status) => this(status: status);

  @override
  AdminProduct tags(List<String> tags) => this(tags: tags);

  @override
  AdminProduct title(String title) => this(title: title);

  @override
  AdminProduct unitLabel(String unitLabel) => this(unitLabel: unitLabel);

  @override
  AdminProduct updatedAt(DateTime updatedAt) => this(updatedAt: updatedAt);

  @override
  AdminProduct variants(List<AdminVariant> variants) =>
      this(variants: variants);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminProduct(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminProduct(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminProduct call({
    Object? badges = const $CopyWithPlaceholder(),
    Object? category = const $CopyWithPlaceholder(),
    Object? createdAt = const $CopyWithPlaceholder(),
    Object? description = const $CopyWithPlaceholder(),
    Object? featuredRank = const $CopyWithPlaceholder(),
    Object? gstRateAboveSlabBps = const $CopyWithPlaceholder(),
    Object? gstRateBps = const $CopyWithPlaceholder(),
    Object? gstSlabThresholdAmount = const $CopyWithPlaceholder(),
    Object? hsnCode = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? images = const $CopyWithPlaceholder(),
    Object? shortNote = const $CopyWithPlaceholder(),
    Object? slug = const $CopyWithPlaceholder(),
    Object? specs = const $CopyWithPlaceholder(),
    Object? status = const $CopyWithPlaceholder(),
    Object? tags = const $CopyWithPlaceholder(),
    Object? title = const $CopyWithPlaceholder(),
    Object? unitLabel = const $CopyWithPlaceholder(),
    Object? updatedAt = const $CopyWithPlaceholder(),
    Object? variants = const $CopyWithPlaceholder(),
  }) {
    return AdminProduct(
      badges: badges == const $CopyWithPlaceholder()
          ? _value.badges
          // ignore: cast_nullable_to_non_nullable
          : badges as List<AdminProductBadgesEnum>,
      category: category == const $CopyWithPlaceholder()
          ? _value.category
          // ignore: cast_nullable_to_non_nullable
          : category as CategoryRef?,
      createdAt: createdAt == const $CopyWithPlaceholder()
          ? _value.createdAt
          // ignore: cast_nullable_to_non_nullable
          : createdAt as DateTime,
      description: description == const $CopyWithPlaceholder()
          ? _value.description
          // ignore: cast_nullable_to_non_nullable
          : description as String?,
      featuredRank: featuredRank == const $CopyWithPlaceholder()
          ? _value.featuredRank
          // ignore: cast_nullable_to_non_nullable
          : featuredRank as int,
      gstRateAboveSlabBps: gstRateAboveSlabBps == const $CopyWithPlaceholder()
          ? _value.gstRateAboveSlabBps
          // ignore: cast_nullable_to_non_nullable
          : gstRateAboveSlabBps as int?,
      gstRateBps: gstRateBps == const $CopyWithPlaceholder()
          ? _value.gstRateBps
          // ignore: cast_nullable_to_non_nullable
          : gstRateBps as int,
      gstSlabThresholdAmount:
          gstSlabThresholdAmount == const $CopyWithPlaceholder()
          ? _value.gstSlabThresholdAmount
          // ignore: cast_nullable_to_non_nullable
          : gstSlabThresholdAmount as int?,
      hsnCode: hsnCode == const $CopyWithPlaceholder()
          ? _value.hsnCode
          // ignore: cast_nullable_to_non_nullable
          : hsnCode as String?,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      images: images == const $CopyWithPlaceholder()
          ? _value.images
          // ignore: cast_nullable_to_non_nullable
          : images as List<ProductImageOut>,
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
      status: status == const $CopyWithPlaceholder()
          ? _value.status
          // ignore: cast_nullable_to_non_nullable
          : status as AdminProductStatusEnum,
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
      updatedAt: updatedAt == const $CopyWithPlaceholder()
          ? _value.updatedAt
          // ignore: cast_nullable_to_non_nullable
          : updatedAt as DateTime,
      variants: variants == const $CopyWithPlaceholder()
          ? _value.variants
          // ignore: cast_nullable_to_non_nullable
          : variants as List<AdminVariant>,
    );
  }
}

extension $AdminProductCopyWith on AdminProduct {
  /// Returns a callable class that can be used as follows: `instanceOfAdminProduct.copyWith(...)` or like so:`instanceOfAdminProduct.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminProductCWProxy get copyWith => _$AdminProductCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminProduct _$AdminProductFromJson(
  Map<String, dynamic> json,
) => $checkedCreate(
  'AdminProduct',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'badges',
        'category',
        'created_at',
        'description',
        'featured_rank',
        'gst_rate_above_slab_bps',
        'gst_rate_bps',
        'gst_slab_threshold_amount',
        'hsn_code',
        'id',
        'images',
        'short_note',
        'slug',
        'specs',
        'status',
        'tags',
        'title',
        'unit_label',
        'updated_at',
        'variants',
      ],
    );
    final val = AdminProduct(
      badges: $checkedConvert(
        'badges',
        (v) => (v as List<dynamic>)
            .map((e) => $enumDecode(_$AdminProductBadgesEnumEnumMap, e))
            .toList(),
      ),
      category: $checkedConvert(
        'category',
        (v) =>
            v == null ? null : CategoryRef.fromJson(v as Map<String, dynamic>),
      ),
      createdAt: $checkedConvert(
        'created_at',
        (v) => DateTime.parse(v as String),
      ),
      description: $checkedConvert('description', (v) => v as String?),
      featuredRank: $checkedConvert('featured_rank', (v) => (v as num).toInt()),
      gstRateAboveSlabBps: $checkedConvert(
        'gst_rate_above_slab_bps',
        (v) => (v as num?)?.toInt(),
      ),
      gstRateBps: $checkedConvert('gst_rate_bps', (v) => (v as num).toInt()),
      gstSlabThresholdAmount: $checkedConvert(
        'gst_slab_threshold_amount',
        (v) => (v as num?)?.toInt(),
      ),
      hsnCode: $checkedConvert('hsn_code', (v) => v as String?),
      id: $checkedConvert('id', (v) => v as String),
      images: $checkedConvert(
        'images',
        (v) => (v as List<dynamic>)
            .map((e) => ProductImageOut.fromJson(e as Map<String, dynamic>))
            .toList(),
      ),
      shortNote: $checkedConvert('short_note', (v) => v as String?),
      slug: $checkedConvert('slug', (v) => v as String),
      specs: $checkedConvert(
        'specs',
        (v) => (v as List<dynamic>)
            .map((e) => ProductSpec.fromJson(e as Map<String, dynamic>))
            .toList(),
      ),
      status: $checkedConvert(
        'status',
        (v) => $enumDecode(_$AdminProductStatusEnumEnumMap, v),
      ),
      tags: $checkedConvert(
        'tags',
        (v) => (v as List<dynamic>).map((e) => e as String).toList(),
      ),
      title: $checkedConvert('title', (v) => v as String),
      unitLabel: $checkedConvert('unit_label', (v) => v as String),
      updatedAt: $checkedConvert(
        'updated_at',
        (v) => DateTime.parse(v as String),
      ),
      variants: $checkedConvert(
        'variants',
        (v) => (v as List<dynamic>)
            .map((e) => AdminVariant.fromJson(e as Map<String, dynamic>))
            .toList(),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'createdAt': 'created_at',
    'featuredRank': 'featured_rank',
    'gstRateAboveSlabBps': 'gst_rate_above_slab_bps',
    'gstRateBps': 'gst_rate_bps',
    'gstSlabThresholdAmount': 'gst_slab_threshold_amount',
    'hsnCode': 'hsn_code',
    'shortNote': 'short_note',
    'unitLabel': 'unit_label',
    'updatedAt': 'updated_at',
  },
);

Map<String, dynamic> _$AdminProductToJson(AdminProduct instance) =>
    <String, dynamic>{
      'badges': instance.badges
          .map((e) => _$AdminProductBadgesEnumEnumMap[e]!)
          .toList(),
      'category': instance.category?.toJson(),
      'created_at': instance.createdAt.toIso8601String(),
      'description': instance.description,
      'featured_rank': instance.featuredRank,
      'gst_rate_above_slab_bps': instance.gstRateAboveSlabBps,
      'gst_rate_bps': instance.gstRateBps,
      'gst_slab_threshold_amount': instance.gstSlabThresholdAmount,
      'hsn_code': instance.hsnCode,
      'id': instance.id,
      'images': instance.images.map((e) => e.toJson()).toList(),
      'short_note': instance.shortNote,
      'slug': instance.slug,
      'specs': instance.specs.map((e) => e.toJson()).toList(),
      'status': _$AdminProductStatusEnumEnumMap[instance.status]!,
      'tags': instance.tags,
      'title': instance.title,
      'unit_label': instance.unitLabel,
      'updated_at': instance.updatedAt.toIso8601String(),
      'variants': instance.variants.map((e) => e.toJson()).toList(),
    };

const _$AdminProductBadgesEnumEnumMap = {
  AdminProductBadgesEnum.organic: 'organic',
  AdminProductBadgesEnum.bestSeller: 'best_seller',
  AdminProductBadgesEnum.bulkSave: 'bulk_save',
  AdminProductBadgesEnum.newArrival: 'new_arrival',
};

const _$AdminProductStatusEnumEnumMap = {
  AdminProductStatusEnum.draft: 'draft',
  AdminProductStatusEnum.active: 'active',
  AdminProductStatusEnum.archived: 'archived',
};
