//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'user_profile.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class UserProfile {
  /// Returns a new [UserProfile] instance.
  UserProfile({

    required  this.email,

    required  this.fullName,

    required  this.id,

    required  this.phone,

    required  this.role,
  });

  @JsonKey(
    
    name: r'email',
    required: true,
    includeIfNull: true,
  )


  final String? email;



  @JsonKey(
    
    name: r'full_name',
    required: true,
    includeIfNull: true,
  )


  final String? fullName;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'phone',
    required: true,
    includeIfNull: true,
  )


  final String? phone;



      /// `admin` can use /api/v1/admin/_*.
  @JsonKey(
    
    name: r'role',
    required: true,
    includeIfNull: false,
  )


  final UserProfileRoleEnum role;





    @override
    bool operator ==(Object other) => identical(this, other) || other is UserProfile &&
      other.email == email &&
      other.fullName == fullName &&
      other.id == id &&
      other.phone == phone &&
      other.role == role;

    @override
    int get hashCode =>
        (email == null ? 0 : email.hashCode) +
        (fullName == null ? 0 : fullName.hashCode) +
        id.hashCode +
        (phone == null ? 0 : phone.hashCode) +
        role.hashCode;

  factory UserProfile.fromJson(Map<String, dynamic> json) => _$UserProfileFromJson(json);

  Map<String, dynamic> toJson() => _$UserProfileToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

/// `admin` can use /api/v1/admin/_*.
enum UserProfileRoleEnum {
@JsonValue(r'customer')
customer(r'customer'),
@JsonValue(r'admin')
admin(r'admin');

const UserProfileRoleEnum(this.value);

final String value;

@override
String toString() => value;
}


