//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'gst_breakdown.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class GstBreakdown {
  /// Returns a new [GstBreakdown] instance.
  GstBreakdown({

    required  this.cgst,

    required  this.igst,

    required  this.sgst,

    required  this.total,
  });

  @JsonKey(
    
    name: r'cgst',
    required: true,
    includeIfNull: false,
  )


  final Money cgst;



  @JsonKey(
    
    name: r'igst',
    required: true,
    includeIfNull: false,
  )


  final Money igst;



  @JsonKey(
    
    name: r'sgst',
    required: true,
    includeIfNull: false,
  )


  final Money sgst;



  @JsonKey(
    
    name: r'total',
    required: true,
    includeIfNull: false,
  )


  final Money total;





    @override
    bool operator ==(Object other) => identical(this, other) || other is GstBreakdown &&
      other.cgst == cgst &&
      other.igst == igst &&
      other.sgst == sgst &&
      other.total == total;

    @override
    int get hashCode =>
        cgst.hashCode +
        igst.hashCode +
        sgst.hashCode +
        total.hashCode;

  factory GstBreakdown.fromJson(Map<String, dynamic> json) => _$GstBreakdownFromJson(json);

  Map<String, dynamic> toJson() => _$GstBreakdownToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

