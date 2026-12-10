//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'place_order.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class PlaceOrder {
  /// Returns a new [PlaceOrder] instance.
  PlaceOrder({

    required  this.addressId,

    required  this.expectedTotal,

    required  this.paymentMethod,
  });

      /// Delivery address from the address book; snapshotted on the order.
  @JsonKey(
    
    name: r'address_id',
    required: true,
    includeIfNull: false,
  )


  final String addressId;



      /// The total the user confirmed (cart `summary.total`). If the live total differs, the order is refused with `409 price_changed` and nothing is charged.
  @JsonKey(
    
    name: r'expected_total',
    required: true,
    includeIfNull: false,
  )


  final Money expectedTotal;



      /// `cod` = Cash on Delivery (order confirmed now). `online` = pay via the payment gateway; stock is held for the payment window.
  @JsonKey(
    
    name: r'payment_method',
    required: true,
    includeIfNull: false,
  )


  final PlaceOrderPaymentMethodEnum paymentMethod;





    @override
    bool operator ==(Object other) => identical(this, other) || other is PlaceOrder &&
      other.addressId == addressId &&
      other.expectedTotal == expectedTotal &&
      other.paymentMethod == paymentMethod;

    @override
    int get hashCode =>
        addressId.hashCode +
        expectedTotal.hashCode +
        paymentMethod.hashCode;

  factory PlaceOrder.fromJson(Map<String, dynamic> json) => _$PlaceOrderFromJson(json);

  Map<String, dynamic> toJson() => _$PlaceOrderToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

/// `cod` = Cash on Delivery (order confirmed now). `online` = pay via the payment gateway; stock is held for the payment window.
enum PlaceOrderPaymentMethodEnum {
@JsonValue(r'cod')
cod(r'cod'),
@JsonValue(r'online')
online(r'online');

const PlaceOrderPaymentMethodEnum(this.value);

final String value;

@override
String toString() => value;
}


