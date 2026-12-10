//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/category_ref.dart';
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_product_summary.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminProductSummary {
  /// Returns a new [AdminProductSummary] instance.
  AdminProductSummary({

    required  this.available,

    required  this.category,

    required  this.id,

    required  this.minPrice,

    required  this.slug,

    required  this.status,

    required  this.title,

    required  this.updatedAt,

    required  this.variantCount,
  });

      /// Sum of available units over active variants.
  @JsonKey(
    
    name: r'available',
    required: true,
    includeIfNull: false,
  )


  final int available;



  @JsonKey(
    
    name: r'category',
    required: true,
    includeIfNull: true,
  )


  final CategoryRef? category;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'min_price',
    required: true,
    includeIfNull: true,
  )


  final Money? minPrice;



  @JsonKey(
    
    name: r'slug',
    required: true,
    includeIfNull: false,
  )


  final String slug;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final AdminProductSummaryStatusEnum status;



  @JsonKey(
    
    name: r'title',
    required: true,
    includeIfNull: false,
  )


  final String title;



  @JsonKey(
    
    name: r'updated_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime updatedAt;



  @JsonKey(
    
    name: r'variant_count',
    required: true,
    includeIfNull: false,
  )


  final int variantCount;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminProductSummary &&
      other.available == available &&
      other.category == category &&
      other.id == id &&
      other.minPrice == minPrice &&
      other.slug == slug &&
      other.status == status &&
      other.title == title &&
      other.updatedAt == updatedAt &&
      other.variantCount == variantCount;

    @override
    int get hashCode =>
        available.hashCode +
        (category == null ? 0 : category.hashCode) +
        id.hashCode +
        (minPrice == null ? 0 : minPrice.hashCode) +
        slug.hashCode +
        status.hashCode +
        title.hashCode +
        updatedAt.hashCode +
        variantCount.hashCode;

  factory AdminProductSummary.fromJson(Map<String, dynamic> json) => _$AdminProductSummaryFromJson(json);

  Map<String, dynamic> toJson() => _$AdminProductSummaryToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum AdminProductSummaryStatusEnum {
@JsonValue(r'draft')
draft(r'draft'),
@JsonValue(r'active')
active(r'active'),
@JsonValue(r'archived')
archived(r'archived');

const AdminProductSummaryStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


