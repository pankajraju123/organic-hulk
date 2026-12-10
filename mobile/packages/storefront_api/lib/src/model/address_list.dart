//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/address_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'address_list.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AddressList {
  /// Returns a new [AddressList] instance.
  AddressList({

    required  this.data,
  });

      /// Default first, then most recently updated.
  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<AddressOut> data;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AddressList &&
      other.data == data;

    @override
    int get hashCode =>
        data.hashCode;

  factory AddressList.fromJson(Map<String, dynamic> json) => _$AddressListFromJson(json);

  Map<String, dynamic> toJson() => _$AddressListToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

