//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/gst_slab.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'product_gst.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ProductGst {
  /// Returns a new [ProductGst] instance.
  ProductGst({

    required  this.hsnCode,

     this.pricesIncludeGst = true,

    required  this.rateBps,

    required  this.slab,
  });

  @JsonKey(
    
    name: r'hsn_code',
    required: true,
    includeIfNull: true,
  )


  final String? hsnCode;



      /// Always true: every price includes GST (SOT §3 GST).
  @JsonKey(
    defaultValue: true,
    name: r'prices_include_gst',
    required: false,
    includeIfNull: false,
  )


  final bool? pricesIncludeGst;



      /// Base GST rate in basis points (1800 = 18%).
  @JsonKey(
    
    name: r'rate_bps',
    required: true,
    includeIfNull: false,
  )


  final int rateBps;



      /// Optional price-based slab (e.g. apparel).
  @JsonKey(
    
    name: r'slab',
    required: true,
    includeIfNull: true,
  )


  final GstSlab? slab;





    @override
    bool operator ==(Object other) => identical(this, other) || other is ProductGst &&
      other.hsnCode == hsnCode &&
      other.pricesIncludeGst == pricesIncludeGst &&
      other.rateBps == rateBps &&
      other.slab == slab;

    @override
    int get hashCode =>
        (hsnCode == null ? 0 : hsnCode.hashCode) +
        pricesIncludeGst.hashCode +
        rateBps.hashCode +
        (slab == null ? 0 : slab.hashCode);

  factory ProductGst.fromJson(Map<String, dynamic> json) => _$ProductGstFromJson(json);

  Map<String, dynamic> toJson() => _$ProductGstToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

