//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'cart_summary.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CartSummary {
  /// Returns a new [CartSummary] instance.
  CartSummary({

    required  this.amountToFreeDelivery,

    required  this.deliveryCharge,

    required  this.freeDeliveryThreshold,

    required  this.gstIncluded,

    required  this.subtotal,

    required  this.total,
  });

      /// 0 when delivery is already free.
  @JsonKey(
    
    name: r'amount_to_free_delivery',
    required: true,
    includeIfNull: false,
  )


  final Money amountToFreeDelivery;



  @JsonKey(
    
    name: r'delivery_charge',
    required: true,
    includeIfNull: false,
  )


  final Money deliveryCharge;



  @JsonKey(
    
    name: r'free_delivery_threshold',
    required: true,
    includeIfNull: false,
  )


  final Money freeDeliveryThreshold;



      /// GST inside total (lines + delivery).
  @JsonKey(
    
    name: r'gst_included',
    required: true,
    includeIfNull: false,
  )


  final Money gstIncluded;



  @JsonKey(
    
    name: r'subtotal',
    required: true,
    includeIfNull: false,
  )


  final Money subtotal;



  @JsonKey(
    
    name: r'total',
    required: true,
    includeIfNull: false,
  )


  final Money total;





    @override
    bool operator ==(Object other) => identical(this, other) || other is CartSummary &&
      other.amountToFreeDelivery == amountToFreeDelivery &&
      other.deliveryCharge == deliveryCharge &&
      other.freeDeliveryThreshold == freeDeliveryThreshold &&
      other.gstIncluded == gstIncluded &&
      other.subtotal == subtotal &&
      other.total == total;

    @override
    int get hashCode =>
        amountToFreeDelivery.hashCode +
        deliveryCharge.hashCode +
        freeDeliveryThreshold.hashCode +
        gstIncluded.hashCode +
        subtotal.hashCode +
        total.hashCode;

  factory CartSummary.fromJson(Map<String, dynamic> json) => _$CartSummaryFromJson(json);

  Map<String, dynamic> toJson() => _$CartSummaryToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

