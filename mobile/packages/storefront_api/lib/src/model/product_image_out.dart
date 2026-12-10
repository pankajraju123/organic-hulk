//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'product_image_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ProductImageOut {
  /// Returns a new [ProductImageOut] instance.
  ProductImageOut({

    required  this.alt,

    required  this.height,

    required  this.url,

    required  this.width,
  });

  @JsonKey(
    
    name: r'alt',
    required: true,
    includeIfNull: false,
  )


  final String alt;



  @JsonKey(
    
    name: r'height',
    required: true,
    includeIfNull: false,
  )


  final int height;



      /// Absolute URL (API-served /media/ paths are resolved).
  @JsonKey(
    
    name: r'url',
    required: true,
    includeIfNull: false,
  )


  final String url;



      /// Intrinsic pixel width; reserve space to avoid layout shift.
  @JsonKey(
    
    name: r'width',
    required: true,
    includeIfNull: false,
  )


  final int width;





    @override
    bool operator ==(Object other) => identical(this, other) || other is ProductImageOut &&
      other.alt == alt &&
      other.height == height &&
      other.url == url &&
      other.width == width;

    @override
    int get hashCode =>
        alt.hashCode +
        height.hashCode +
        url.hashCode +
        width.hashCode;

  factory ProductImageOut.fromJson(Map<String, dynamic> json) => _$ProductImageOutFromJson(json);

  Map<String, dynamic> toJson() => _$ProductImageOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

