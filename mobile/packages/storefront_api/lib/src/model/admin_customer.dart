//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_customer.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminCustomer {
  /// Returns a new [AdminCustomer] instance.
  AdminCustomer({

    required  this.email,

    required  this.id,
  });

  @JsonKey(
    
    name: r'email',
    required: true,
    includeIfNull: true,
  )


  final String? email;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminCustomer &&
      other.email == email &&
      other.id == id;

    @override
    int get hashCode =>
        (email == null ? 0 : email.hashCode) +
        id.hashCode;

  factory AdminCustomer.fromJson(Map<String, dynamic> json) => _$AdminCustomerFromJson(json);

  Map<String, dynamic> toJson() => _$AdminCustomerToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

