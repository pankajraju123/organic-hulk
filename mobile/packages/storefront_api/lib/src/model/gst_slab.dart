//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'gst_slab.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class GstSlab {
  /// Returns a new [GstSlab] instance.
  GstSlab({

    required  this.rateAboveBps,

    required  this.threshold,
  });

      /// Rate when the taxable value exceeds the threshold.
  @JsonKey(
    
    name: r'rate_above_bps',
    required: true,
    includeIfNull: false,
  )


  final int rateAboveBps;



      /// Per-unit taxable value at the base rate.
  @JsonKey(
    
    name: r'threshold',
    required: true,
    includeIfNull: false,
  )


  final Money threshold;





    @override
    bool operator ==(Object other) => identical(this, other) || other is GstSlab &&
      other.rateAboveBps == rateAboveBps &&
      other.threshold == threshold;

    @override
    int get hashCode =>
        rateAboveBps.hashCode +
        threshold.hashCode;

  factory GstSlab.fromJson(Map<String, dynamic> json) => _$GstSlabFromJson(json);

  Map<String, dynamic> toJson() => _$GstSlabToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

