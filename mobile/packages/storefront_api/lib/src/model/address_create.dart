//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'address_create.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AddressCreate {
  /// Returns a new [AddressCreate] instance.
  AddressCreate({

    required  this.city,

    required  this.fullName,

     this.isDefault = false,

     this.landmark,

    required  this.line1,

     this.line2,

    required  this.phone,

    required  this.pincode,

    required  this.stateCode,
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



      /// Make this the default. The first address is always default.
  @JsonKey(
    defaultValue: false,
    name: r'is_default',
    required: false,
    includeIfNull: false,
  )


  final bool? isDefault;



  @JsonKey(
    
    name: r'landmark',
    required: false,
    includeIfNull: false,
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
    required: false,
    includeIfNull: false,
  )


  final String? line2;



      /// Indian mobile number; normalised to +91XXXXXXXXXX.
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



      /// GST state code, e.g. 02 = Himachal Pradesh.
  @JsonKey(
    
    name: r'state_code',
    required: true,
    includeIfNull: false,
  )


  final AddressCreateStateCodeEnum stateCode;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AddressCreate &&
      other.city == city &&
      other.fullName == fullName &&
      other.isDefault == isDefault &&
      other.landmark == landmark &&
      other.line1 == line1 &&
      other.line2 == line2 &&
      other.phone == phone &&
      other.pincode == pincode &&
      other.stateCode == stateCode;

    @override
    int get hashCode =>
        city.hashCode +
        fullName.hashCode +
        isDefault.hashCode +
        (landmark == null ? 0 : landmark.hashCode) +
        line1.hashCode +
        (line2 == null ? 0 : line2.hashCode) +
        phone.hashCode +
        pincode.hashCode +
        stateCode.hashCode;

  factory AddressCreate.fromJson(Map<String, dynamic> json) => _$AddressCreateFromJson(json);

  Map<String, dynamic> toJson() => _$AddressCreateToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

/// GST state code, e.g. 02 = Himachal Pradesh.
enum AddressCreateStateCodeEnum {
@JsonValue(r'01')
n01(r'01'),
@JsonValue(r'02')
n02(r'02'),
@JsonValue(r'03')
n03(r'03'),
@JsonValue(r'04')
n04(r'04'),
@JsonValue(r'05')
n05(r'05'),
@JsonValue(r'06')
n06(r'06'),
@JsonValue(r'07')
n07(r'07'),
@JsonValue(r'08')
n08(r'08'),
@JsonValue(r'09')
n09(r'09'),
@JsonValue(r'10')
n10(r'10'),
@JsonValue(r'11')
n11(r'11'),
@JsonValue(r'12')
n12(r'12'),
@JsonValue(r'13')
n13(r'13'),
@JsonValue(r'14')
n14(r'14'),
@JsonValue(r'15')
n15(r'15'),
@JsonValue(r'16')
n16(r'16'),
@JsonValue(r'17')
n17(r'17'),
@JsonValue(r'18')
n18(r'18'),
@JsonValue(r'19')
n19(r'19'),
@JsonValue(r'20')
n20(r'20'),
@JsonValue(r'21')
n21(r'21'),
@JsonValue(r'22')
n22(r'22'),
@JsonValue(r'23')
n23(r'23'),
@JsonValue(r'24')
n24(r'24'),
@JsonValue(r'26')
n26(r'26'),
@JsonValue(r'27')
n27(r'27'),
@JsonValue(r'29')
n29(r'29'),
@JsonValue(r'30')
n30(r'30'),
@JsonValue(r'31')
n31(r'31'),
@JsonValue(r'32')
n32(r'32'),
@JsonValue(r'33')
n33(r'33'),
@JsonValue(r'34')
n34(r'34'),
@JsonValue(r'35')
n35(r'35'),
@JsonValue(r'36')
n36(r'36'),
@JsonValue(r'37')
n37(r'37'),
@JsonValue(r'38')
n38(r'38');

const AddressCreateStateCodeEnum(this.value);

final String value;

@override
String toString() => value;
}


