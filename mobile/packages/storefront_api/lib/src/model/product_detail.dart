//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/variant_detail.dart';
import 'package:storefront_api/src/model/category_ref.dart';
import 'package:storefront_api/src/model/product_gst.dart';
import 'package:storefront_api/src/model/product_spec.dart';
import 'package:storefront_api/src/model/product_image_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'product_detail.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ProductDetail {
  /// Returns a new [ProductDetail] instance.
  ProductDetail({

    required  this.badges,

    required  this.category,

    required  this.description,

    required  this.gst,

    required  this.id,

    required  this.images,

    required  this.inStock,

    required  this.shortNote,

    required  this.slug,

    required  this.specs,

    required  this.tags,

    required  this.title,

    required  this.unitLabel,

    required  this.variants,
  });

  @JsonKey(
    
    name: r'badges',
    required: true,
    includeIfNull: false,
  )


  final List<ProductDetailBadgesEnum> badges;



  @JsonKey(
    
    name: r'category',
    required: true,
    includeIfNull: true,
  )


  final CategoryRef? category;



  @JsonKey(
    
    name: r'description',
    required: true,
    includeIfNull: true,
  )


  final String? description;



  @JsonKey(
    
    name: r'gst',
    required: true,
    includeIfNull: false,
  )


  final ProductGst gst;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



      /// In display order; may be empty.
  @JsonKey(
    
    name: r'images',
    required: true,
    includeIfNull: false,
  )


  final List<ProductImageOut> images;



  @JsonKey(
    
    name: r'in_stock',
    required: true,
    includeIfNull: false,
  )


  final bool inStock;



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



      /// Specification table rows.
  @JsonKey(
    
    name: r'specs',
    required: true,
    includeIfNull: false,
  )


  final List<ProductSpec> specs;



      /// Short highlights, e.g. `Unpolished`.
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



      /// Sellable variants, cheapest first.
  @JsonKey(
    
    name: r'variants',
    required: true,
    includeIfNull: false,
  )


  final List<VariantDetail> variants;





    @override
    bool operator ==(Object other) => identical(this, other) || other is ProductDetail &&
      other.badges == badges &&
      other.category == category &&
      other.description == description &&
      other.gst == gst &&
      other.id == id &&
      other.images == images &&
      other.inStock == inStock &&
      other.shortNote == shortNote &&
      other.slug == slug &&
      other.specs == specs &&
      other.tags == tags &&
      other.title == title &&
      other.unitLabel == unitLabel &&
      other.variants == variants;

    @override
    int get hashCode =>
        badges.hashCode +
        (category == null ? 0 : category.hashCode) +
        (description == null ? 0 : description.hashCode) +
        gst.hashCode +
        id.hashCode +
        images.hashCode +
        inStock.hashCode +
        (shortNote == null ? 0 : shortNote.hashCode) +
        slug.hashCode +
        specs.hashCode +
        tags.hashCode +
        title.hashCode +
        unitLabel.hashCode +
        variants.hashCode;

  factory ProductDetail.fromJson(Map<String, dynamic> json) => _$ProductDetailFromJson(json);

  Map<String, dynamic> toJson() => _$ProductDetailToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum ProductDetailBadgesEnum {
@JsonValue(r'organic')
organic(r'organic'),
@JsonValue(r'best_seller')
bestSeller(r'best_seller'),
@JsonValue(r'bulk_save')
bulkSave(r'bulk_save'),
@JsonValue(r'new_arrival')
newArrival(r'new_arrival');

const ProductDetailBadgesEnum(this.value);

final String value;

@override
String toString() => value;
}


