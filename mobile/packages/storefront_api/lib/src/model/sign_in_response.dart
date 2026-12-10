//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/user_profile.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'sign_in_response.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SignInResponse {
  /// Returns a new [SignInResponse] instance.
  SignInResponse({

    required  this.accessToken,

    required  this.expiresIn,

    required  this.isNewUser,

    required  this.refreshExpiresIn,

    required  this.refreshToken,

    required  this.tokenType,

    required  this.user,
  });

  @JsonKey(
    
    name: r'access_token',
    required: true,
    includeIfNull: false,
  )


  final String accessToken;



      /// Access-token lifetime in seconds.
  @JsonKey(
    
    name: r'expires_in',
    required: true,
    includeIfNull: false,
  )


  final int expiresIn;



      /// True on first sign-in: prompt for name.
  @JsonKey(
    
    name: r'is_new_user',
    required: true,
    includeIfNull: false,
  )


  final bool isNewUser;



  @JsonKey(
    
    name: r'refresh_expires_in',
    required: true,
    includeIfNull: false,
  )


  final int refreshExpiresIn;



      /// Opaque; rotated on every refresh. Store securely.
  @JsonKey(
    
    name: r'refresh_token',
    required: true,
    includeIfNull: false,
  )


  final String refreshToken;



  @JsonKey(
    
    name: r'token_type',
    required: true,
    includeIfNull: false,
  )


  final SignInResponseTokenTypeEnum tokenType;



  @JsonKey(
    
    name: r'user',
    required: true,
    includeIfNull: false,
  )


  final UserProfile user;





    @override
    bool operator ==(Object other) => identical(this, other) || other is SignInResponse &&
      other.accessToken == accessToken &&
      other.expiresIn == expiresIn &&
      other.isNewUser == isNewUser &&
      other.refreshExpiresIn == refreshExpiresIn &&
      other.refreshToken == refreshToken &&
      other.tokenType == tokenType &&
      other.user == user;

    @override
    int get hashCode =>
        accessToken.hashCode +
        expiresIn.hashCode +
        isNewUser.hashCode +
        refreshExpiresIn.hashCode +
        refreshToken.hashCode +
        tokenType.hashCode +
        user.hashCode;

  factory SignInResponse.fromJson(Map<String, dynamic> json) => _$SignInResponseFromJson(json);

  Map<String, dynamic> toJson() => _$SignInResponseToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum SignInResponseTokenTypeEnum {
@JsonValue(r'bearer')
bearer(r'bearer');

const SignInResponseTokenTypeEnum(this.value);

final String value;

@override
String toString() => value;
}


