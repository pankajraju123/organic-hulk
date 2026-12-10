//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/order_gst.dart';
import 'package:storefront_api/src/model/payment_summary_out.dart';
import 'package:storefront_api/src/model/money.dart';
import 'package:storefront_api/src/model/order_item_out.dart';
import 'package:storefront_api/src/model/shipping_address_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'order_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OrderOut {
  /// Returns a new [OrderOut] instance.
  OrderOut({

    required  this.cancellationReason,

    required  this.cancelledAt,

    required  this.createdAt,

    required  this.deliveryCharge,

    required  this.gst,

    required  this.id,

    required  this.items,

    required  this.number,

    required  this.payment,

    required  this.paymentExpiresAt,

    required  this.paymentMethod,

    required  this.refundDue,

    required  this.shippingAddress,

    required  this.status,

    required  this.subtotal,

    required  this.total,
  });

  @JsonKey(
    
    name: r'cancellation_reason',
    required: true,
    includeIfNull: true,
  )


  final OrderOutCancellationReasonEnum? cancellationReason;



  @JsonKey(
    
    name: r'cancelled_at',
    required: true,
    includeIfNull: true,
  )


  final DateTime? cancelledAt;



  @JsonKey(
    
    name: r'created_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime createdAt;



  @JsonKey(
    
    name: r'delivery_charge',
    required: true,
    includeIfNull: false,
  )


  final Money deliveryCharge;



  @JsonKey(
    
    name: r'gst',
    required: true,
    includeIfNull: false,
  )


  final OrderGst gst;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'items',
    required: true,
    includeIfNull: false,
  )


  final List<OrderItemOut> items;



  @JsonKey(
    
    name: r'number',
    required: true,
    includeIfNull: false,
  )


  final String number;



      /// Latest payment attempt (COD: created at placement; online: after POST /orders/{id}/payments). Null for an online order not yet started.
  @JsonKey(
    
    name: r'payment',
    required: true,
    includeIfNull: true,
  )


  final PaymentSummaryOut? payment;



      /// Online orders: pay before this time or the order is cancelled and the held stock released. Null for COD.
  @JsonKey(
    
    name: r'payment_expires_at',
    required: true,
    includeIfNull: true,
  )


  final DateTime? paymentExpiresAt;



  @JsonKey(
    
    name: r'payment_method',
    required: true,
    includeIfNull: false,
  )


  final OrderOutPaymentMethodEnum paymentMethod;



      /// True when a payment succeeded but the order stayed cancelled. Refunds are handled manually for now.
  @JsonKey(
    
    name: r'refund_due',
    required: true,
    includeIfNull: false,
  )


  final bool refundDue;



  @JsonKey(
    
    name: r'shipping_address',
    required: true,
    includeIfNull: false,
  )


  final ShippingAddressOut shippingAddress;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final OrderOutStatusEnum status;



  @JsonKey(
    
    name: r'subtotal',
    required: true,
    includeIfNull: false,
  )


  final Money subtotal;



      /// subtotal + delivery_charge; GST is included, not added.
  @JsonKey(
    
    name: r'total',
    required: true,
    includeIfNull: false,
  )


  final Money total;





    @override
    bool operator ==(Object other) => identical(this, other) || other is OrderOut &&
      other.cancellationReason == cancellationReason &&
      other.cancelledAt == cancelledAt &&
      other.createdAt == createdAt &&
      other.deliveryCharge == deliveryCharge &&
      other.gst == gst &&
      other.id == id &&
      other.items == items &&
      other.number == number &&
      other.payment == payment &&
      other.paymentExpiresAt == paymentExpiresAt &&
      other.paymentMethod == paymentMethod &&
      other.refundDue == refundDue &&
      other.shippingAddress == shippingAddress &&
      other.status == status &&
      other.subtotal == subtotal &&
      other.total == total;

    @override
    int get hashCode =>
        (cancellationReason == null ? 0 : cancellationReason.hashCode) +
        (cancelledAt == null ? 0 : cancelledAt.hashCode) +
        createdAt.hashCode +
        deliveryCharge.hashCode +
        gst.hashCode +
        id.hashCode +
        items.hashCode +
        number.hashCode +
        (payment == null ? 0 : payment.hashCode) +
        (paymentExpiresAt == null ? 0 : paymentExpiresAt.hashCode) +
        paymentMethod.hashCode +
        refundDue.hashCode +
        shippingAddress.hashCode +
        status.hashCode +
        subtotal.hashCode +
        total.hashCode;

  factory OrderOut.fromJson(Map<String, dynamic> json) => _$OrderOutFromJson(json);

  Map<String, dynamic> toJson() => _$OrderOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum OrderOutCancellationReasonEnum {
@JsonValue(r'customer')
customer(r'customer'),
@JsonValue(r'payment_failed')
paymentFailed(r'payment_failed'),
@JsonValue(r'payment_expired')
paymentExpired(r'payment_expired'),
@JsonValue(r'seller')
seller(r'seller'),
@JsonValue(r'delivery_failed')
deliveryFailed(r'delivery_failed');

const OrderOutCancellationReasonEnum(this.value);

final String value;

@override
String toString() => value;
}


enum OrderOutPaymentMethodEnum {
@JsonValue(r'cod')
cod(r'cod'),
@JsonValue(r'online')
online(r'online');

const OrderOutPaymentMethodEnum(this.value);

final String value;

@override
String toString() => value;
}


enum OrderOutStatusEnum {
@JsonValue(r'pending_payment')
pendingPayment(r'pending_payment'),
@JsonValue(r'confirmed')
confirmed(r'confirmed'),
@JsonValue(r'paid')
paid(r'paid'),
@JsonValue(r'fulfilled')
fulfilled(r'fulfilled'),
@JsonValue(r'cancelled')
cancelled(r'cancelled'),
@JsonValue(r'refunded')
refunded(r'refunded'),
@JsonValue(r'partially_refunded')
partiallyRefunded(r'partially_refunded');

const OrderOutStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


