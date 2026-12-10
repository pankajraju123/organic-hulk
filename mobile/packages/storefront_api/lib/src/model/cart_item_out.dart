//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:storefront_api/src/model/product_image_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'cart_item_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CartItemOut {
  /// Returns a new [CartItemOut] instance.
  CartItemOut({

    required  this.addedUnitPrice,

    required  this.availableQuantity,

    required  this.gstIncluded,

     this.image,

    required  this.lineTotal,

    required  this.maxQuantity,

    required  this.options,

    required  this.priceChanged,

    required  this.productId,

    required  this.productSlug,

    required  this.productTitle,

    required  this.quantity,

    required  this.sku,

    required  this.status,

    required  this.unitPrice,

    required  this.variantId,

    required  this.variantName,
  });

      /// Unit price when first added to the cart.
  @JsonKey(
    
    name: r'added_unit_price',
    required: true,
    includeIfNull: false,
  )


  final Money addedUnitPrice;



  @JsonKey(
    
    name: r'available_quantity',
    required: true,
    includeIfNull: false,
  )


  final int availableQuantity;



      /// GST contained in line_total.
  @JsonKey(
    
    name: r'gst_included',
    required: true,
    includeIfNull: false,
  )


  final Money gstIncluded;



      /// The product's first image (thumbnail), if any.
  @JsonKey(
    
    name: r'image',
    required: false,
    includeIfNull: false,
  )


  final ProductImageOut? image;



  @JsonKey(
    
    name: r'line_total',
    required: true,
    includeIfNull: false,
  )


  final Money lineTotal;



      /// Highest quantity that can be set right now.
  @JsonKey(
    
    name: r'max_quantity',
    required: true,
    includeIfNull: false,
  )


  final int maxQuantity;



  @JsonKey(
    
    name: r'options',
    required: true,
    includeIfNull: false,
  )


  final Map<String, Object> options;



      /// True if the live price differs from when added.
  @JsonKey(
    
    name: r'price_changed',
    required: true,
    includeIfNull: false,
  )


  final bool priceChanged;



  @JsonKey(
    
    name: r'product_id',
    required: true,
    includeIfNull: false,
  )


  final String productId;



  @JsonKey(
    
    name: r'product_slug',
    required: true,
    includeIfNull: false,
  )


  final String productSlug;



  @JsonKey(
    
    name: r'product_title',
    required: true,
    includeIfNull: false,
  )


  final String productTitle;



  @JsonKey(
    
    name: r'quantity',
    required: true,
    includeIfNull: false,
  )


  final int quantity;



  @JsonKey(
    
    name: r'sku',
    required: true,
    includeIfNull: false,
  )


  final String sku;



      /// Only `ok` lines count towards totals and checkout.
  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final CartItemOutStatusEnum status;



      /// Live GST-inclusive unit price.
  @JsonKey(
    
    name: r'unit_price',
    required: true,
    includeIfNull: false,
  )


  final Money unitPrice;



  @JsonKey(
    
    name: r'variant_id',
    required: true,
    includeIfNull: false,
  )


  final String variantId;



  @JsonKey(
    
    name: r'variant_name',
    required: true,
    includeIfNull: false,
  )


  final String variantName;





    @override
    bool operator ==(Object other) => identical(this, other) || other is CartItemOut &&
      other.addedUnitPrice == addedUnitPrice &&
      other.availableQuantity == availableQuantity &&
      other.gstIncluded == gstIncluded &&
      other.image == image &&
      other.lineTotal == lineTotal &&
      other.maxQuantity == maxQuantity &&
      other.options == options &&
      other.priceChanged == priceChanged &&
      other.productId == productId &&
      other.productSlug == productSlug &&
      other.productTitle == productTitle &&
      other.quantity == quantity &&
      other.sku == sku &&
      other.status == status &&
      other.unitPrice == unitPrice &&
      other.variantId == variantId &&
      other.variantName == variantName;

    @override
    int get hashCode =>
        addedUnitPrice.hashCode +
        availableQuantity.hashCode +
        gstIncluded.hashCode +
        (image == null ? 0 : image.hashCode) +
        lineTotal.hashCode +
        maxQuantity.hashCode +
        options.hashCode +
        priceChanged.hashCode +
        productId.hashCode +
        productSlug.hashCode +
        productTitle.hashCode +
        quantity.hashCode +
        sku.hashCode +
        status.hashCode +
        unitPrice.hashCode +
        variantId.hashCode +
        variantName.hashCode;

  factory CartItemOut.fromJson(Map<String, dynamic> json) => _$CartItemOutFromJson(json);

  Map<String, dynamic> toJson() => _$CartItemOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

/// Only `ok` lines count towards totals and checkout.
enum CartItemOutStatusEnum {
@JsonValue(r'ok')
ok(r'ok'),
@JsonValue(r'insufficient_stock')
insufficientStock(r'insufficient_stock'),
@JsonValue(r'out_of_stock')
outOfStock(r'out_of_stock'),
@JsonValue(r'unavailable')
unavailable(r'unavailable');

const CartItemOutStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


