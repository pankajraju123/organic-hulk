//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'email_otp_verify.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class EmailOtpVerify {
  /// Returns a new [EmailOtpVerify] instance.
  EmailOtpVerify({

    required  this.code,

    required  this.email,
  });

  @JsonKey(
    
    name: r'code',
    required: true,
    includeIfNull: false,
  )


  final String code;



      /// Email address; trimmed and lowercased.
  @JsonKey(
    
    name: r'email',
    required: true,
    includeIfNull: false,
  )


  final String email;





    @override
    bool operator ==(Object other) => identical(this, other) || other is EmailOtpVerify &&
      other.code == code &&
      other.email == email;

    @override
    int get hashCode =>
        code.hashCode +
        email.hashCode;

  factory EmailOtpVerify.fromJson(Map<String, dynamic> json) => _$EmailOtpVerifyFromJson(json);

  Map<String, dynamic> toJson() => _$EmailOtpVerifyToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

