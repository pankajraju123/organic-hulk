//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_order_action_in.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminOrderActionIn {
  /// Returns a new [AdminOrderActionIn] instance.
  AdminOrderActionIn({

    required  this.action,
  });

      /// `fulfill`: paid/confirmed → fulfilled (COD: cash collected). `cancel`: pending_payment/confirmed → cancelled (stock released / restocked). `delivery_failed`: COD confirmed → cancelled, restocked, COD payment failed.
  @JsonKey(
    
    name: r'action',
    required: true,
    includeIfNull: false,
  )


  final AdminOrderActionInActionEnum action;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminOrderActionIn &&
      other.action == action;

    @override
    int get hashCode =>
        action.hashCode;

  factory AdminOrderActionIn.fromJson(Map<String, dynamic> json) => _$AdminOrderActionInFromJson(json);

  Map<String, dynamic> toJson() => _$AdminOrderActionInToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

/// `fulfill`: paid/confirmed → fulfilled (COD: cash collected). `cancel`: pending_payment/confirmed → cancelled (stock released / restocked). `delivery_failed`: COD confirmed → cancelled, restocked, COD payment failed.
enum AdminOrderActionInActionEnum {
@JsonValue(r'fulfill')
fulfill(r'fulfill'),
@JsonValue(r'cancel')
cancel(r'cancel'),
@JsonValue(r'delivery_failed')
deliveryFailed(r'delivery_failed');

const AdminOrderActionInActionEnum(this.value);

final String value;

@override
String toString() => value;
}


