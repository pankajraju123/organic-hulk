//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:storefront_api/src/model/gst_breakdown.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'order_item_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OrderItemOut {
  /// Returns a new [OrderItemOut] instance.
  OrderItemOut({

    required  this.gst,

    required  this.gstRateBps,

    required  this.hsnCode,

    required  this.lineTotal,

    required  this.quantity,

    required  this.sku,

    required  this.title,

    required  this.unitPrice,

    required  this.variantId,
  });

      /// GST included in `line_total`.
  @JsonKey(
    
    name: r'gst',
    required: true,
    includeIfNull: false,
  )


  final GstBreakdown gst;



      /// Effective rate after any price slab.
  @JsonKey(
    
    name: r'gst_rate_bps',
    required: true,
    includeIfNull: false,
  )


  final int gstRateBps;



  @JsonKey(
    
    name: r'hsn_code',
    required: true,
    includeIfNull: true,
  )


  final String? hsnCode;



  @JsonKey(
    
    name: r'line_total',
    required: true,
    includeIfNull: false,
  )


  final Money lineTotal;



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



      /// Product title + variant name, as at order time.
  @JsonKey(
    
    name: r'title',
    required: true,
    includeIfNull: false,
  )


  final String title;



      /// GST-inclusive, as at order time.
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





    @override
    bool operator ==(Object other) => identical(this, other) || other is OrderItemOut &&
      other.gst == gst &&
      other.gstRateBps == gstRateBps &&
      other.hsnCode == hsnCode &&
      other.lineTotal == lineTotal &&
      other.quantity == quantity &&
      other.sku == sku &&
      other.title == title &&
      other.unitPrice == unitPrice &&
      other.variantId == variantId;

    @override
    int get hashCode =>
        gst.hashCode +
        gstRateBps.hashCode +
        (hsnCode == null ? 0 : hsnCode.hashCode) +
        lineTotal.hashCode +
        quantity.hashCode +
        sku.hashCode +
        title.hashCode +
        unitPrice.hashCode +
        variantId.hashCode;

  factory OrderItemOut.fromJson(Map<String, dynamic> json) => _$OrderItemOutFromJson(json);

  Map<String, dynamic> toJson() => _$OrderItemOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

