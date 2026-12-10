//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'payment_summary_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class PaymentSummaryOut {
  /// Returns a new [PaymentSummaryOut] instance.
  PaymentSummaryOut({

    required  this.amount,

    required  this.id,

    required  this.provider,

    required  this.status,
  });

  @JsonKey(
    
    name: r'amount',
    required: true,
    includeIfNull: false,
  )


  final Money amount;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'provider',
    required: true,
    includeIfNull: false,
  )


  final PaymentSummaryOutProviderEnum provider;



  @JsonKey(
    
    name: r'status',
    required: true,
    includeIfNull: false,
  )


  final PaymentSummaryOutStatusEnum status;





    @override
    bool operator ==(Object other) => identical(this, other) || other is PaymentSummaryOut &&
      other.amount == amount &&
      other.id == id &&
      other.provider == provider &&
      other.status == status;

    @override
    int get hashCode =>
        amount.hashCode +
        id.hashCode +
        provider.hashCode +
        status.hashCode;

  factory PaymentSummaryOut.fromJson(Map<String, dynamic> json) => _$PaymentSummaryOutFromJson(json);

  Map<String, dynamic> toJson() => _$PaymentSummaryOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum PaymentSummaryOutProviderEnum {
@JsonValue(r'cod')
cod(r'cod'),
@JsonValue(r'simulated')
simulated(r'simulated'),
@JsonValue(r'razorpay')
razorpay(r'razorpay');

const PaymentSummaryOutProviderEnum(this.value);

final String value;

@override
String toString() => value;
}


enum PaymentSummaryOutStatusEnum {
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

const PaymentSummaryOutStatusEnum(this.value);

final String value;

@override
String toString() => value;
}


