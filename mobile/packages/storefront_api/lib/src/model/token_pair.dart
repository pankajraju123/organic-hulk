//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'token_pair.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class TokenPair {
  /// Returns a new [TokenPair] instance.
  TokenPair({

    required  this.accessToken,

    required  this.expiresIn,

    required  this.refreshExpiresIn,

    required  this.refreshToken,

    required  this.tokenType,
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


  final TokenPairTokenTypeEnum tokenType;





    @override
    bool operator ==(Object other) => identical(this, other) || other is TokenPair &&
      other.accessToken == accessToken &&
      other.expiresIn == expiresIn &&
      other.refreshExpiresIn == refreshExpiresIn &&
      other.refreshToken == refreshToken &&
      other.tokenType == tokenType;

    @override
    int get hashCode =>
        accessToken.hashCode +
        expiresIn.hashCode +
        refreshExpiresIn.hashCode +
        refreshToken.hashCode +
        tokenType.hashCode;

  factory TokenPair.fromJson(Map<String, dynamic> json) => _$TokenPairFromJson(json);

  Map<String, dynamic> toJson() => _$TokenPairToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum TokenPairTokenTypeEnum {
@JsonValue(r'bearer')
bearer(r'bearer');

const TokenPairTokenTypeEnum(this.value);

final String value;

@override
String toString() => value;
}


