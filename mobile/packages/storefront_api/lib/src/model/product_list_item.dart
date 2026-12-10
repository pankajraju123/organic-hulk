//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/category_ref.dart';
import 'package:storefront_api/src/model/money.dart';
import 'package:storefront_api/src/model/default_variant.dart';
import 'package:storefront_api/src/model/product_image_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'product_list_item.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ProductListItem {
  /// Returns a new [ProductListItem] instance.
  ProductListItem({

    required  this.badges,

    required  this.category,

    required  this.defaultVariant,

    required  this.id,

    required  this.image,

    required  this.inStock,

    required  this.maxPrice,

    required  this.minPrice,

    required  this.shortNote,

    required  this.slug,

    required  this.title,

    required  this.unitLabel,

    required  this.variantCount,
  });

  @JsonKey(
    
    name: r'badges',
    required: true,
    includeIfNull: false,
  )


  final List<ProductListItemBadgesEnum> badges;



  @JsonKey(
    
    name: r'category',
    required: true,
    includeIfNull: true,
  )


  final CategoryRef? category;



  @JsonKey(
    
    name: r'default_variant',
    required: true,
    includeIfNull: false,
  )


  final DefaultVariant defaultVariant;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



      /// First image, if any.
  @JsonKey(
    
    name: r'image',
    required: true,
    includeIfNull: true,
  )


  final ProductImageOut? image;



      /// True if any sellable variant has available stock.
  @JsonKey(
    
    name: r'in_stock',
    required: true,
    includeIfNull: false,
  )


  final bool inStock;



      /// Highest GST-inclusive price among sellable variants.
  @JsonKey(
    
    name: r'max_price',
    required: true,
    includeIfNull: false,
  )


  final Money maxPrice;



      /// Lowest GST-inclusive price among sellable variants.
  @JsonKey(
    
    name: r'min_price',
    required: true,
    includeIfNull: false,
  )


  final Money minPrice;



      /// One line shown under the title.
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
    
    name: r'title',
    required: true,
    includeIfNull: false,
  )


  final String title;



      /// Price suffix, e.g. `pack` → `₹189 / pack`.
  @JsonKey(
    
    name: r'unit_label',
    required: true,
    includeIfNull: false,
  )


  final String unitLabel;



      /// Sellable variants (pack sizes).
  @JsonKey(
    
    name: r'variant_count',
    required: true,
    includeIfNull: false,
  )


  final int variantCount;





    @override
    bool operator ==(Object other) => identical(this, other) || other is ProductListItem &&
      other.badges == badges &&
      other.category == category &&
      other.defaultVariant == defaultVariant &&
      other.id == id &&
      other.image == image &&
      other.inStock == inStock &&
      other.maxPrice == maxPrice &&
      other.minPrice == minPrice &&
      other.shortNote == shortNote &&
      other.slug == slug &&
      other.title == title &&
      other.unitLabel == unitLabel &&
      other.variantCount == variantCount;

    @override
    int get hashCode =>
        badges.hashCode +
        (category == null ? 0 : category.hashCode) +
        defaultVariant.hashCode +
        id.hashCode +
        (image == null ? 0 : image.hashCode) +
        inStock.hashCode +
        maxPrice.hashCode +
        minPrice.hashCode +
        (shortNote == null ? 0 : shortNote.hashCode) +
        slug.hashCode +
        title.hashCode +
        unitLabel.hashCode +
        variantCount.hashCode;

  factory ProductListItem.fromJson(Map<String, dynamic> json) => _$ProductListItemFromJson(json);

  Map<String, dynamic> toJson() => _$ProductListItemToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum ProductListItemBadgesEnum {
@JsonValue(r'organic')
organic(r'organic'),
@JsonValue(r'best_seller')
bestSeller(r'best_seller'),
@JsonValue(r'bulk_save')
bulkSave(r'bulk_save'),
@JsonValue(r'new_arrival')
newArrival(r'new_arrival');

const ProductListItemBadgesEnum(this.value);

final String value;

@override
String toString() => value;
}


