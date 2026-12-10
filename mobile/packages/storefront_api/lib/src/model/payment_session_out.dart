//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'payment_session_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class PaymentSessionOut {
  /// Returns a new [PaymentSessionOut] instance.
  PaymentSessionOut({

    required  this.amount,

    required  this.checkoutUrl,

    required  this.expiresAt,

    required  this.orderId,

    required  this.orderNumber,

    required  this.paymentId,

    required  this.provider,

    required  this.providerOrderId,

    required  this.razorpayKeyId,

    required  this.status,
  });

  @JsonKey(
    
    name: r'amount',
    required: true,
    includeIfNull: false,
  )


  final Money amount;



      /// simulated: open this page (browser / WebView) to pay, fail or cancel.
  @JsonKey(
    
    name: r'checkout_url',
    required: true,
    includeIfNull: true,
  )


  final String? checkoutUrl;



      /// Pay before this, or the order is cancelled.
  @JsonKey(
    
    name: r'expires_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime expiresAt;



  @JsonKey(
    
    name: r'order_id',
    required: true,
    includeIfNull: false,
  )


  final String orderId;



  @JsonKey(
    
    name: r'order_number',
    required: true,
    includeIfNull: false,
  )


  final String orderNumber;



  @JsonKey(
    
    name: r'payment_id',
    required: true,
    includeIfNull: false,
  )


  final String paymentId;



  @JsonKey(
    
    name: r'provider',
    required: true,
    includeIfNull: false,
  )


  final PaymentSessionOutProviderEnum provider;



  @JsonKey(
    
    name: r'provider_order_id',
    required: true,
    includeIfNull: false,
  )


  final String providerOrderId;



      /// razorpay: open Razorpay Checkout with this key and `provider_order_id`.
  @JsonKey(
    
    name: r'razorpay_key_id',
    required: true,
    includeIfNull: true,
  )


  final String? razorpayKeyId;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final PaymentSessionOutStatusEnum status;





    @override
    bool operator ==(Object other) => identical(this, other) || other is PaymentSessionOut &&
      other.amount == amount &&
      other.checkoutUrl == checkoutUrl &&
      other.expiresAt == expiresAt &&
      other.orderId == orderId &&
      other.orderNumber == orderNumber &&
      other.paymentId == paymentId &&
      other.provider == provider &&
      other.providerOrderId == providerOrderId &&
      other.razorpayKeyId == razorpayKeyId &&
      other.status == status;

    @override
    int get hashCode =>
        amount.hashCode +
        (checkoutUrl == null ? 0 : checkoutUrl.hashCode) +
        expiresAt.hashCode +
        orderId.hashCode +
        orderNumber.hashCode +
        paymentId.hashCode +
        provider.hashCode +
        providerOrderId.hashCode +
        (razorpayKeyId == null ? 0 : razorpayKeyId.hashCode) +
        status.hashCode;

  factory PaymentSessionOut.fromJson(Map<String, dynamic> json) => _$PaymentSessionOutFromJson(json);

  Map<String, dynamic> toJson() => _$PaymentSessionOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum PaymentSessionOutProviderEnum {
@JsonValue(r'simulated')
simulated(r'simulated'),
@JsonValue(r'razorpay')
razorpay(r'razorpay');

const PaymentSessionOutProviderEnum(this.value);

final String value;

@override
String toString() => value;
}


enum PaymentSessionOutStatusEnum {
@JsonValue(r'requires_action')
requiresAction(r'requires_action'),
@JsonValue(r'processing')
processing(r'processing'),
@JsonValue(r'succeeded')
succeeded(r'succeeded'),
@JsonValue(r'failed')
failed(r'failed'),
@JsonValue(r'refunded')
refunded(r'refunded'),
@JsonValue(r'partially_refunded')
partiallyRefunded(r'partially_refunded');

const PaymentSessionOutStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


