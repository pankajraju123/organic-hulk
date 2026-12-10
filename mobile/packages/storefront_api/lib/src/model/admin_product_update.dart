//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/spec_in.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_product_update.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminProductUpdate {
  /// Returns a new [AdminProductUpdate] instance.
  AdminProductUpdate({

     this.badges,

     this.categorySlug,

     this.description,

     this.featuredRank,

     this.gstRateAboveSlabBps,

     this.gstRateBps,

     this.gstSlabThresholdAmount,

     this.hsnCode,

     this.shortNote,

     this.slug,

     this.specs,

     this.status,

     this.tags,

     this.title,

     this.unitLabel,
  });

  @JsonKey(
    
    name: r'badges',
    required: false,
    includeIfNull: false,
  )


  final List<AdminProductUpdateBadgesEnum>? badges;



  @JsonKey(
    
    name: r'category_slug',
    required: false,
    includeIfNull: false,
  )


  final String? categorySlug;



  @JsonKey(
    
    name: r'description',
    required: false,
    includeIfNull: false,
  )


  final String? description;



          // minimum: 0
          // maximum: 1000000
  @JsonKey(
    
    name: r'featured_rank',
    required: false,
    includeIfNull: false,
  )


  final int? featuredRank;



      /// Basis points: 1800 = 18%.
          // minimum: 0
          // maximum: 10000
  @JsonKey(
    
    name: r'gst_rate_above_slab_bps',
    required: false,
    includeIfNull: false,
  )


  final int? gstRateAboveSlabBps;



      /// Basis points: 1800 = 18%.
          // minimum: 0
          // maximum: 10000
  @JsonKey(
    
    name: r'gst_rate_bps',
    required: false,
    includeIfNull: false,
  )


  final int? gstRateBps;



          // minimum: 0
  @JsonKey(
    
    name: r'gst_slab_threshold_amount',
    required: false,
    includeIfNull: false,
  )


  final int? gstSlabThresholdAmount;



  @JsonKey(
    
    name: r'hsn_code',
    required: false,
    includeIfNull: false,
  )


  final String? hsnCode;



  @JsonKey(
    
    name: r'short_note',
    required: false,
    includeIfNull: false,
  )


  final String? shortNote;



  @JsonKey(
    
    name: r'slug',
    required: false,
    includeIfNull: false,
  )


  final String? slug;



  @JsonKey(
    
    name: r'specs',
    required: false,
    includeIfNull: false,
  )


  final List<SpecIn>? specs;



  @JsonKey(
    
    name: r'status',
    required: false,
    includeIfNull: false,
  )


  final AdminProductUpdateStatusEnum? status;



  @JsonKey(
    
    name: r'tags',
    required: false,
    includeIfNull: false,
  )


  final List<String>? tags;



  @JsonKey(
    
    name: r'title',
    required: false,
    includeIfNull: false,
  )


  final String? title;



  @JsonKey(
    
    name: r'unit_label',
    required: false,
    includeIfNull: false,
  )


  final String? unitLabel;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminProductUpdate &&
      other.badges == badges &&
      other.categorySlug == categorySlug &&
      other.description == description &&
      other.featuredRank == featuredRank &&
      other.gstRateAboveSlabBps == gstRateAboveSlabBps &&
      other.gstRateBps == gstRateBps &&
      other.gstSlabThresholdAmount == gstSlabThresholdAmount &&
      other.hsnCode == hsnCode &&
      other.shortNote == shortNote &&
      other.slug == slug &&
      other.specs == specs &&
      other.status == status &&
      other.tags == tags &&
      other.title == title &&
      other.unitLabel == unitLabel;

    @override
    int get hashCode =>
        (badges == null ? 0 : badges.hashCode) +
        (categorySlug == null ? 0 : categorySlug.hashCode) +
        (description == null ? 0 : description.hashCode) +
        (featuredRank == null ? 0 : featuredRank.hashCode) +
        (gstRateAboveSlabBps == null ? 0 : gstRateAboveSlabBps.hashCode) +
        (gstRateBps == null ? 0 : gstRateBps.hashCode) +
        (gstSlabThresholdAmount == null ? 0 : gstSlabThresholdAmount.hashCode) +
        (hsnCode == null ? 0 : hsnCode.hashCode) +
        (shortNote == null ? 0 : shortNote.hashCode) +
        (slug == null ? 0 : slug.hashCode) +
        (specs == null ? 0 : specs.hashCode) +
        (status == null ? 0 : status.hashCode) +
        (tags == null ? 0 : tags.hashCode) +
        (title == null ? 0 : title.hashCode) +
        (unitLabel == null ? 0 : unitLabel.hashCode);

  factory AdminProductUpdate.fromJson(Map<String, dynamic> json) => _$AdminProductUpdateFromJson(json);

  Map<String, dynamic> toJson() => _$AdminProductUpdateToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum AdminProductUpdateBadgesEnum {
@JsonValue(r'organic')
organic(r'organic'),
@JsonValue(r'best_seller')
bestSeller(r'best_seller'),
@JsonValue(r'bulk_save')
bulkSave(r'bulk_save'),
@JsonValue(r'new_arrival')
newArrival(r'new_arrival');

const AdminProductUpdateBadgesEnum(this.value);

final String value;

@override
String toString() => value;
}


enum AdminProductUpdateStatusEnum {
@JsonValue(r'draft')
draft(r'draft'),
@JsonValue(r'active')
active(r'active'),
@JsonValue(r'archived')
archived(r'archived');

const AdminProductUpdateStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


