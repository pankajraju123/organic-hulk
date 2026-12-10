//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_order_summary.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminOrderSummary {
  /// Returns a new [AdminOrderSummary] instance.
  AdminOrderSummary({

    required  this.createdAt,

    required  this.customerEmail,

    required  this.id,

    required  this.itemCount,

    required  this.number,

    required  this.paymentMethod,

    required  this.paymentStatus,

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
    
    name: r'customer_email',
    required: true,
    includeIfNull: true,
  )


  final String? customerEmail;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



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
    
    name: r'payment_method',
    required: true,
    includeIfNull: false,
  )


  final AdminOrderSummaryPaymentMethodEnum paymentMethod;



  @JsonKey(
    
    name: r'payment_status',
    required: true,
    includeIfNull: true,
  )


  final String? paymentStatus;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final String status;



  @JsonKey(
    
    name: r'total',
    required: true,
    includeIfNull: false,
  )


  final Money total;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminOrderSummary &&
      other.createdAt == createdAt &&
      other.customerEmail == customerEmail &&
      other.id == id &&
      other.itemCount == itemCount &&
      other.number == number &&
      other.paymentMethod == paymentMethod &&
      other.paymentStatus == paymentStatus &&
      other.status == status &&
      other.total == total;

    @override
    int get hashCode =>
        createdAt.hashCode +
        (customerEmail == null ? 0 : customerEmail.hashCode) +
        id.hashCode +
        itemCount.hashCode +
        number.hashCode +
        paymentMethod.hashCode +
        (paymentStatus == null ? 0 : paymentStatus.hashCode) +
        status.hashCode +
        total.hashCode;

  factory AdminOrderSummary.fromJson(Map<String, dynamic> json) => _$AdminOrderSummaryFromJson(json);

  Map<String, dynamic> toJson() => _$AdminOrderSummaryToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum AdminOrderSummaryPaymentMethodEnum {
@JsonValue(r'cod')
cod(r'cod'),
@JsonValue(r'online')
online(r'online');

const AdminOrderSummaryPaymentMethodEnum(this.value);

final String value;

@override
String toString() => value;
}


