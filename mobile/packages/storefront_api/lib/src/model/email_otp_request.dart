//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'email_otp_request.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class EmailOtpRequest {
  /// Returns a new [EmailOtpRequest] instance.
  EmailOtpRequest({

    required  this.email,
  });

      /// Email address; trimmed and lowercased.
  @JsonKey(
    
    name: r'email',
    required: true,
    includeIfNull: false,
  )


  final String email;





    @override
    bool operator ==(Object other) => identical(this, other) || other is EmailOtpRequest &&
      other.email == email;

    @override
    int get hashCode =>
        email.hashCode;

  factory EmailOtpRequest.fromJson(Map<String, dynamic> json) => _$EmailOtpRequestFromJson(json);

  Map<String, dynamic> toJson() => _$EmailOtpRequestToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

