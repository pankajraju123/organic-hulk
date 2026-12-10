//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/admin_customer.dart';
import 'package:storefront_api/src/model/order_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_order.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminOrder {
  /// Returns a new [AdminOrder] instance.
  AdminOrder({

    required  this.allowedActions,

    required  this.customer,

    required  this.order,
  });

  @JsonKey(
    
    name: r'allowed_actions',
    required: true,
    includeIfNull: false,
  )


  final List<AdminOrderAllowedActionsEnum> allowedActions;



  @JsonKey(
    
    name: r'customer',
    required: true,
    includeIfNull: false,
  )


  final AdminCustomer customer;



  @JsonKey(
    
    name: r'order',
    required: true,
    includeIfNull: false,
  )


  final OrderOut order;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminOrder &&
      other.allowedActions == allowedActions &&
      other.customer == customer &&
      other.order == order;

    @override
    int get hashCode =>
        allowedActions.hashCode +
        customer.hashCode +
        order.hashCode;

  factory AdminOrder.fromJson(Map<String, dynamic> json) => _$AdminOrderFromJson(json);

  Map<String, dynamic> toJson() => _$AdminOrderToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum AdminOrderAllowedActionsEnum {
@JsonValue(r'fulfill')
fulfill(r'fulfill'),
@JsonValue(r'cancel')
cancel(r'cancel'),
@JsonValue(r'delivery_failed')
deliveryFailed(r'delivery_failed');

const AdminOrderAllowedActionsEnum(this.value);

final String value;

@override
String toString() => value;
}


