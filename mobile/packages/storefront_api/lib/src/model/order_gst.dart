//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'order_gst.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OrderGst {
  /// Returns a new [OrderGst] instance.
  OrderGst({

    required  this.cgst,

    required  this.deliveryGst,

    required  this.deliveryGstRateBps,

    required  this.igst,

    required  this.placeOfSupplyStateCode,

    required  this.sellerStateCode,

    required  this.sgst,

    required  this.supplyType,

    required  this.total,
  });

  @JsonKey(
    
    name: r'cgst',
    required: true,
    includeIfNull: false,
  )


  final Money cgst;



      /// GST included in `delivery_charge`.
  @JsonKey(
    
    name: r'delivery_gst',
    required: true,
    includeIfNull: false,
  )


  final Money deliveryGst;



      /// Principal line's rate.
  @JsonKey(
    
    name: r'delivery_gst_rate_bps',
    required: true,
    includeIfNull: false,
  )


  final int deliveryGstRateBps;



  @JsonKey(
    
    name: r'igst',
    required: true,
    includeIfNull: false,
  )


  final Money igst;



  @JsonKey(
    
    name: r'place_of_supply_state_code',
    required: true,
    includeIfNull: false,
  )


  final String placeOfSupplyStateCode;



  @JsonKey(
    
    name: r'seller_state_code',
    required: true,
    includeIfNull: false,
  )


  final String sellerStateCode;



  @JsonKey(
    
    name: r'sgst',
    required: true,
    includeIfNull: false,
  )


  final Money sgst;



      /// intra_state = CGST + SGST; inter_state = IGST.
  @JsonKey(
    
    name: r'supply_type',
    required: true,
    includeIfNull: false,
  )


  final OrderGstSupplyTypeEnum supplyType;



  @JsonKey(
    
    name: r'total',
    required: true,
    includeIfNull: false,
  )


  final Money total;





    @override
    bool operator ==(Object other) => identical(this, other) || other is OrderGst &&
      other.cgst == cgst &&
      other.deliveryGst == deliveryGst &&
      other.deliveryGstRateBps == deliveryGstRateBps &&
      other.igst == igst &&
      other.placeOfSupplyStateCode == placeOfSupplyStateCode &&
      other.sellerStateCode == sellerStateCode &&
      other.sgst == sgst &&
      other.supplyType == supplyType &&
      other.total == total;

    @override
    int get hashCode =>
        cgst.hashCode +
        deliveryGst.hashCode +
        deliveryGstRateBps.hashCode +
        igst.hashCode +
        placeOfSupplyStateCode.hashCode +
        sellerStateCode.hashCode +
        sgst.hashCode +
        supplyType.hashCode +
        total.hashCode;

  factory OrderGst.fromJson(Map<String, dynamic> json) => _$OrderGstFromJson(json);

  Map<String, dynamic> toJson() => _$OrderGstToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

/// intra_state = CGST + SGST; inter_state = IGST.
enum OrderGstSupplyTypeEnum {
@JsonValue(r'intra_state')
intraState(r'intra_state'),
@JsonValue(r'inter_state')
interState(r'inter_state');

const OrderGstSupplyTypeEnum(this.value);

final String value;

@override
String toString() => value;
}


