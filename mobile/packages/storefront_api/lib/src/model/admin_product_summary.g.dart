// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_product_summary.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminProductSummaryCWProxy {
  AdminProductSummary available(int available);

  AdminProductSummary category(CategoryRef? category);

  AdminProductSummary id(String id);

  AdminProductSummary minPrice(Money? minPrice);

  AdminProductSummary slug(String slug);

  AdminProductSummary status(AdminProductSummaryStatusEnum status);

  AdminProductSummary title(String title);

  AdminProductSummary updatedAt(DateTime updatedAt);

  AdminProductSummary variantCount(int variantCount);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminProductSummary(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminProductSummary(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminProductSummary call({
    int available,
    CategoryRef? category,
    String id,
    Money? minPrice,
    String slug,
    AdminProductSummaryStatusEnum status,
    String title,
    DateTime updatedAt,
    int variantCount,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminProductSummary.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminProductSummary.copyWith.fieldName(...)`
class _$AdminProductSummaryCWProxyImpl implements _$AdminProductSummaryCWProxy {
  const _$AdminProductSummaryCWProxyImpl(this._value);

  final AdminProductSummary _value;

  @override
  AdminProductSummary available(int available) => this(available: available);

  @override
  AdminProductSummary category(CategoryRef? category) =>
      this(category: category);

  @override
  AdminProductSummary id(String id) => this(id: id);

  @override
  AdminProductSummary minPrice(Money? minPrice) => this(minPrice: minPrice);

  @override
  AdminProductSummary slug(String slug) => this(slug: slug);

  @override
  AdminProductSummary status(AdminProductSummaryStatusEnum status) =>
      this(status: status);

  @override
  AdminProductSummary title(String title) => this(title: title);

  @override
  AdminProductSummary updatedAt(DateTime updatedAt) =>
      this(updatedAt: updatedAt);

  @override
  AdminProductSummary variantCount(int variantCount) =>
      this(variantCount: variantCount);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminProductSummary(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminProductSummary(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminProductSummary call({
    Object? available = const $CopyWithPlaceholder(),
    Object? category = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? minPrice = const $CopyWithPlaceholder(),
    Object? slug = const $CopyWithPlaceholder(),
    Object? status = const $CopyWithPlaceholder(),
    Object? title = const $CopyWithPlaceholder(),
    Object? updatedAt = const $CopyWithPlaceholder(),
    Object? variantCount = const $CopyWithPlaceholder(),
  }) {
    return AdminProductSummary(
      available: available == const $CopyWithPlaceholder()
          ? _value.available
          // ignore: cast_nullable_to_non_nullable
          : available as int,
      category: category == const $CopyWithPlaceholder()
          ? _value.category
          // ignore: cast_nullable_to_non_nullable
          : category as CategoryRef?,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      minPrice: minPrice == const $CopyWithPlaceholder()
          ? _value.minPrice
          // ignore: cast_nullable_to_non_nullable
          : minPrice as Money?,
      slug: slug == const $CopyWithPlaceholder()
          ? _value.slug
          // ignore: cast_nullable_to_non_nullable
          : slug as String,
      status: status == const $CopyWithPlaceholder()
          ? _value.status
          // ignore: cast_nullable_to_non_nullable
          : status as AdminProductSummaryStatusEnum,
      title: title == const $CopyWithPlaceholder()
          ? _value.title
          // ignore: cast_nullable_to_non_nullable
          : title as String,
      updatedAt: updatedAt == const $CopyWithPlaceholder()
          ? _value.updatedAt
          // ignore: cast_nullable_to_non_nullable
          : updatedAt as DateTime,
      variantCount: variantCount == const $CopyWithPlaceholder()
          ? _value.variantCount
          // ignore: cast_nullable_to_non_nullable
          : variantCount as int,
    );
  }
}

extension $AdminProductSummaryCopyWith on AdminProductSummary {
  /// Returns a callable class that can be used as follows: `instanceOfAdminProductSummary.copyWith(...)` or like so:`instanceOfAdminProductSummary.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminProductSummaryCWProxy get copyWith =>
      _$AdminProductSummaryCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminProductSummary _$AdminProductSummaryFromJson(
  Map<String, dynamic> json,
) => $checkedCreate(
  'AdminProductSummary',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'available',
        'category',
        'id',
        'min_price',
        'slug',
        'status',
        'title',
        'updated_at',
        'variant_count',
      ],
    );
    final val = AdminProductSummary(
      available: $checkedConvert('available', (v) => (v as num).toInt()),
      category: $checkedConvert(
        'category',
        (v) =>
            v == null ? null : CategoryRef.fromJson(v as Map<String, dynamic>),
      ),
      id: $checkedConvert('id', (v) => v as String),
      minPrice: $checkedConvert(
        'min_price',
        (v) => v == null ? null : Money.fromJson(v as Map<String, dynamic>),
      ),
      slug: $checkedConvert('slug', (v) => v as String),
      status: $checkedConvert(
        'status',
        (v) => $enumDecode(_$AdminProductSummaryStatusEnumEnumMap, v),
      ),
      title: $checkedConvert('title', (v) => v as String),
      updatedAt: $checkedConvert(
        'updated_at',
        (v) => DateTime.parse(v as String),
      ),
      variantCount: $checkedConvert('variant_count', (v) => (v as num).toInt()),
    );
    return val;
  },
  fieldKeyMap: const {
    'minPrice': 'min_price',
    'updatedAt': 'updated_at',
    'variantCount': 'variant_count',
  },
);

Map<String, dynamic> _$AdminProductSummaryToJson(
  AdminProductSummary instance,
) => <String, dynamic>{
  'available': instance.available,
  'category': instance.category?.toJson(),
  'id': instance.id,
  'min_price': instance.minPrice?.toJson(),
  'slug': instance.slug,
  'status': _$AdminProductSummaryStatusEnumEnumMap[instance.status]!,
  'title': instance.title,
  'updated_at': instance.updatedAt.toIso8601String(),
  'variant_count': instance.variantCount,
};

const _$AdminProductSummaryStatusEnumEnumMap = {
  AdminProductSummaryStatusEnum.draft: 'draft',
  AdminProductSummaryStatusEnum.active: 'active',
  AdminProductSummaryStatusEnum.archived: 'archived',
};
