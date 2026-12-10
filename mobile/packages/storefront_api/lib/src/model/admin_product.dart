//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/admin_variant.dart';
import 'package:storefront_api/src/model/category_ref.dart';
import 'package:storefront_api/src/model/product_spec.dart';
import 'package:storefront_api/src/model/product_image_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_product.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminProduct {
  /// Returns a new [AdminProduct] instance.
  AdminProduct({

    required  this.badges,

    required  this.category,

    required  this.createdAt,

    required  this.description,

    required  this.featuredRank,

    required  this.gstRateAboveSlabBps,

    required  this.gstRateBps,

    required  this.gstSlabThresholdAmount,

    required  this.hsnCode,

    required  this.id,

    required  this.images,

    required  this.shortNote,

    required  this.slug,

    required  this.specs,

    required  this.status,

    required  this.tags,

    required  this.title,

    required  this.unitLabel,

    required  this.updatedAt,

    required  this.variants,
  });

  @JsonKey(
    
    name: r'badges',
    required: true,
    includeIfNull: false,
  )


  final List<AdminProductBadgesEnum> badges;



  @JsonKey(
    
    name: r'category',
    required: true,
    includeIfNull: true,
  )


  final CategoryRef? category;



  @JsonKey(
    
    name: r'created_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime createdAt;



  @JsonKey(
    
    name: r'description',
    required: true,
    includeIfNull: true,
  )


  final String? description;



  @JsonKey(
    
    name: r'featured_rank',
    required: true,
    includeIfNull: false,
  )


  final int featuredRank;



  @JsonKey(
    
    name: r'gst_rate_above_slab_bps',
    required: true,
    includeIfNull: true,
  )


  final int? gstRateAboveSlabBps;



  @JsonKey(
    
    name: r'gst_rate_bps',
    required: true,
    includeIfNull: false,
  )


  final int gstRateBps;



  @JsonKey(
    
    name: r'gst_slab_threshold_amount',
    required: true,
    includeIfNull: true,
  )


  final int? gstSlabThresholdAmount;



  @JsonKey(
    
    name: r'hsn_code',
    required: true,
    includeIfNull: true,
  )


  final String? hsnCode;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'images',
    required: true,
    includeIfNull: false,
  )


  final List<ProductImageOut> images;



  @JsonKey(
    
    name: r'short_note',
    required: true,
    includeIfNull: true,
  )


  final String? shortNote;



  @JsonKey(
    
    name: r'slug',
    required: true,
    includeIfNull: false,
  )


  final String slug;



  @JsonKey(
    
    name: r'specs',
    required: true,
    includeIfNull: false,
  )


  final List<ProductSpec> specs;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final AdminProductStatusEnum status;



  @JsonKey(
    
    name: r'tags',
    required: true,
    includeIfNull: false,
  )


  final List<String> tags;



  @JsonKey(
    
    name: r'title',
    required: true,
    includeIfNull: false,
  )


  final String title;



  @JsonKey(
    
    name: r'unit_label',
    required: true,
    includeIfNull: false,
  )


  final String unitLabel;



  @JsonKey(
    
    name: r'updated_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime updatedAt;



      /// Not deleted; inactive ones included.
  @JsonKey(
    
    name: r'variants',
    required: true,
    includeIfNull: false,
  )


  final List<AdminVariant> variants;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminProduct &&
      other.badges == badges &&
      other.category == category &&
      other.createdAt == createdAt &&
      other.description == description &&
      other.featuredRank == featuredRank &&
      other.gstRateAboveSlabBps == gstRateAboveSlabBps &&
      other.gstRateBps == gstRateBps &&
      other.gstSlabThresholdAmount == gstSlabThresholdAmount &&
      other.hsnCode == hsnCode &&
      other.id == id &&
      other.images == images &&
      other.shortNote == shortNote &&
      other.slug == slug &&
      other.specs == specs &&
      other.status == status &&
      other.tags == tags &&
      other.title == title &&
      other.unitLabel == unitLabel &&
      other.updatedAt == updatedAt &&
      other.variants == variants;

    @override
    int get hashCode =>
        badges.hashCode +
        (category == null ? 0 : category.hashCode) +
        createdAt.hashCode +
        (description == null ? 0 : description.hashCode) +
        featuredRank.hashCode +
        (gstRateAboveSlabBps == null ? 0 : gstRateAboveSlabBps.hashCode) +
        gstRateBps.hashCode +
        (gstSlabThresholdAmount == null ? 0 : gstSlabThresholdAmount.hashCode) +
        (hsnCode == null ? 0 : hsnCode.hashCode) +
        id.hashCode +
        images.hashCode +
        (shortNote == null ? 0 : shortNote.hashCode) +
        slug.hashCode +
        specs.hashCode +
        status.hashCode +
        tags.hashCode +
        title.hashCode +
        unitLabel.hashCode +
        updatedAt.hashCode +
        variants.hashCode;

  factory AdminProduct.fromJson(Map<String, dynamic> json) => _$AdminProductFromJson(json);

  Map<String, dynamic> toJson() => _$AdminProductToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum AdminProductBadgesEnum {
@JsonValue(r'organic')
organic(r'organic'),
@JsonValue(r'best_seller')
bestSeller(r'best_seller'),
@JsonValue(r'bulk_save')
bulkSave(r'bulk_save'),
@JsonValue(r'new_arrival')
newArrival(r'new_arrival');

const AdminProductBadgesEnum(this.value);

final String value;

@override
String toString() => value;
}


enum AdminProductStatusEnum {
@JsonValue(r'draft')
draft(r'draft'),
@JsonValue(r'active')
active(r'active'),
@JsonValue(r'archived')
archived(r'archived');

const AdminProductStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


