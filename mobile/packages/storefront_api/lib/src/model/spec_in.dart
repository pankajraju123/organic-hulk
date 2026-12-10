//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'spec_in.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SpecIn {
  /// Returns a new [SpecIn] instance.
  SpecIn({

    required  this.label,

    required  this.value,
  });

  @JsonKey(
    
    name: r'label',
    required: true,
    includeIfNull: false,
  )


  final String label;



  @JsonKey(
    
    name: r'value',
    required: true,
    includeIfNull: false,
  )


  final String value;





    @override
    bool operator ==(Object other) => identical(this, other) || other is SpecIn &&
      other.label == label &&
      other.value == value;

    @override
    int get hashCode =>
        label.hashCode +
        value.hashCode;

  factory SpecIn.fromJson(Map<String, dynamic> json) => _$SpecInFromJson(json);

  Map<String, dynamic> toJson() => _$SpecInToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

