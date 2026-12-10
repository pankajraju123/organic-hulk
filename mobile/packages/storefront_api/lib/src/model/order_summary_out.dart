//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'order_summary_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OrderSummaryOut {
  /// Returns a new [OrderSummaryOut] instance.
  OrderSummaryOut({

    required  this.createdAt,

    required  this.firstItemTitle,

    required  this.id,

    required  this.itemCount,

    required  this.number,

    required  this.paymentExpiresAt,

    required  this.paymentMethod,

    required  this.status,

    required  this.total,
  });

  @JsonKey(
    
    name: r'created_at',
    required: true,
    includeIfNull: false,
  )


  final DateTime createdAt;



  @JsonKey(
    
    name: r'first_item_title',
    required: true,
    includeIfNull: false,
  )


  final String firstItemTitle;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



      /// Total units across all lines.
  @JsonKey(
    
    name: r'item_count',
    required: true,
    includeIfNull: false,
  )


  final int itemCount;



  @JsonKey(
    
    name: r'number',
    required: true,
    includeIfNull: false,
  )


  final String number;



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


  final OrderSummaryOutPaymentMethodEnum paymentMethod;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final OrderSummaryOutStatusEnum status;



  @JsonKey(
    
    name: r'total',
    required: true,
    includeIfNull: false,
  )


  final Money total;





    @override
    bool operator ==(Object other) => identical(this, other) || other is OrderSummaryOut &&
      other.createdAt == createdAt &&
      other.firstItemTitle == firstItemTitle &&
      other.id == id &&
      other.itemCount == itemCount &&
      other.number == number &&
      other.paymentExpiresAt == paymentExpiresAt &&
      other.paymentMethod == paymentMethod &&
      other.status == status &&
      other.total == total;

    @override
    int get hashCode =>
        createdAt.hashCode +
        firstItemTitle.hashCode +
        id.hashCode +
        itemCount.hashCode +
        number.hashCode +
        (paymentExpiresAt == null ? 0 : paymentExpiresAt.hashCode) +
        paymentMethod.hashCode +
        status.hashCode +
        total.hashCode;

  factory OrderSummaryOut.fromJson(Map<String, dynamic> json) => _$OrderSummaryOutFromJson(json);

  Map<String, dynamic> toJson() => _$OrderSummaryOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum OrderSummaryOutPaymentMethodEnum {
@JsonValue(r'cod')
cod(r'cod'),
@JsonValue(r'online')
online(r'online');

const OrderSummaryOutPaymentMethodEnum(this.value);

final String value;

@override
String toString() => value;
}


enum OrderSummaryOutStatusEnum {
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

const OrderSummaryOutStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


