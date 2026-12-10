//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'error_detail.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ErrorDetail {
  /// Returns a new [ErrorDetail] instance.
  ErrorDetail({

     this.field,

    required  this.issue,

     this.meta,
  });

  @JsonKey(
    
    name: r'field',
    required: false,
    includeIfNull: false,
  )


  final String? field;



  @JsonKey(
    
    name: r'issue',
    required: true,
    includeIfNull: false,
  )


  final String issue;



  @JsonKey(
    
    name: r'meta',
    required: false,
    includeIfNull: false,
  )


  final Map<String, Object>? meta;





    @override
    bool operator ==(Object other) => identical(this, other) || other is ErrorDetail &&
      other.field == field &&
      other.issue == issue &&
      other.meta == meta;

    @override
    int get hashCode =>
        (field == null ? 0 : field.hashCode) +
        issue.hashCode +
        (meta == null ? 0 : meta.hashCode);

  factory ErrorDetail.fromJson(Map<String, dynamic> json) => _$ErrorDetailFromJson(json);

  Map<String, dynamic> toJson() => _$ErrorDetailToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

