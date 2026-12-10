//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'otp_requested.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class OtpRequested {
  /// Returns a new [OtpRequested] instance.
  OtpRequested({

    required  this.expiresInSeconds,

    required  this.resendAfterSeconds,
  });

  @JsonKey(
    
    name: r'expires_in_seconds',
    required: true,
    includeIfNull: false,
  )


  final int expiresInSeconds;



  @JsonKey(
    
    name: r'resend_after_seconds',
    required: true,
    includeIfNull: false,
  )


  final int resendAfterSeconds;





    @override
    bool operator ==(Object other) => identical(this, other) || other is OtpRequested &&
      other.expiresInSeconds == expiresInSeconds &&
      other.resendAfterSeconds == resendAfterSeconds;

    @override
    int get hashCode =>
        expiresInSeconds.hashCode +
        resendAfterSeconds.hashCode;

  factory OtpRequested.fromJson(Map<String, dynamic> json) => _$OtpRequestedFromJson(json);

  Map<String, dynamic> toJson() => _$OtpRequestedToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

