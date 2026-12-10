//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'variant_detail.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class VariantDetail {
  /// Returns a new [VariantDetail] instance.
  VariantDetail({

    required  this.availableQuantity,

    required  this.gstIncluded,

    required  this.gstRateBps,

    required  this.id,

    required  this.inStock,

    required  this.name,

    required  this.options,

    required  this.price,

    required  this.sku,
  });

      /// on_hand - reserved, never negative.
          // minimum: 0
  @JsonKey(
    
    name: r'available_quantity',
    required: true,
    includeIfNull: false,
  )


  final int availableQuantity;



      /// GST contained in one unit's price.
  @JsonKey(
    
    name: r'gst_included',
    required: true,
    includeIfNull: false,
  )


  final Money gstIncluded;



      /// Effective GST rate for this price (after any slab).
  @JsonKey(
    
    name: r'gst_rate_bps',
    required: true,
    includeIfNull: false,
  )


  final int gstRateBps;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'in_stock',
    required: true,
    includeIfNull: false,
  )


  final bool inStock;



  @JsonKey(
    
    name: r'name',
    required: true,
    includeIfNull: false,
  )


  final String name;



  @JsonKey(
    
    name: r'options',
    required: true,
    includeIfNull: false,
  )


  final Map<String, Object> options;



      /// GST-inclusive unit price.
  @JsonKey(
    
    name: r'price',
    required: true,
    includeIfNull: false,
  )


  final Money price;



  @JsonKey(
    
    name: r'sku',
    required: true,
    includeIfNull: false,
  )


  final String sku;





    @override
    bool operator ==(Object other) => identical(this, other) || other is VariantDetail &&
      other.availableQuantity == availableQuantity &&
      other.gstIncluded == gstIncluded &&
      other.gstRateBps == gstRateBps &&
      other.id == id &&
      other.inStock == inStock &&
      other.name == name &&
      other.options == options &&
      other.price == price &&
      other.sku == sku;

    @override
    int get hashCode =>
        availableQuantity.hashCode +
        gstIncluded.hashCode +
        gstRateBps.hashCode +
        id.hashCode +
        inStock.hashCode +
        name.hashCode +
        options.hashCode +
        price.hashCode +
        sku.hashCode;

  factory VariantDetail.fromJson(Map<String, dynamic> json) => _$VariantDetailFromJson(json);

  Map<String, dynamic> toJson() => _$VariantDetailToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

