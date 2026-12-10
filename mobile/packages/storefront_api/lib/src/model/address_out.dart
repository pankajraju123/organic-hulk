//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'address_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AddressOut {
  /// Returns a new [AddressOut] instance.
  AddressOut({

    required  this.city,

    required  this.fullName,

    required  this.id,

    required  this.isDefault,

    required  this.landmark,

    required  this.line1,

    required  this.line2,

    required  this.phone,

    required  this.pincode,

    required  this.stateCode,

    required  this.stateName,
  });

  @JsonKey(
    
    name: r'city',
    required: true,
    includeIfNull: false,
  )


  final String city;



  @JsonKey(
    
    name: r'full_name',
    required: true,
    includeIfNull: false,
  )


  final String fullName;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'is_default',
    required: true,
    includeIfNull: false,
  )


  final bool isDefault;



  @JsonKey(
    
    name: r'landmark',
    required: true,
    includeIfNull: true,
  )


  final String? landmark;



  @JsonKey(
    
    name: r'line1',
    required: true,
    includeIfNull: false,
  )


  final String line1;



  @JsonKey(
    
    name: r'line2',
    required: true,
    includeIfNull: true,
  )


  final String? line2;



  @JsonKey(
    
    name: r'phone',
    required: true,
    includeIfNull: false,
  )


  final String phone;



  @JsonKey(
    
    name: r'pincode',
    required: true,
    includeIfNull: false,
  )


  final String pincode;



  @JsonKey(
    
    name: r'state_code',
    required: true,
    includeIfNull: false,
  )


  final String stateCode;



  @JsonKey(
    
    name: r'state_name',
    required: true,
    includeIfNull: false,
  )


  final String stateName;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AddressOut &&
      other.city == city &&
      other.fullName == fullName &&
      other.id == id &&
      other.isDefault == isDefault &&
      other.landmark == landmark &&
      other.line1 == line1 &&
      other.line2 == line2 &&
      other.phone == phone &&
      other.pincode == pincode &&
      other.stateCode == stateCode &&
      other.stateName == stateName;

    @override
    int get hashCode =>
        city.hashCode +
        fullName.hashCode +
        id.hashCode +
        isDefault.hashCode +
        (landmark == null ? 0 : landmark.hashCode) +
        line1.hashCode +
        (line2 == null ? 0 : line2.hashCode) +
        phone.hashCode +
        pincode.hashCode +
        stateCode.hashCode +
        stateName.hashCode;

  factory AddressOut.fromJson(Map<String, dynamic> json) => _$AddressOutFromJson(json);

  Map<String, dynamic> toJson() => _$AddressOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

