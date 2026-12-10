//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'category_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CategoryOut {
  /// Returns a new [CategoryOut] instance.
  CategoryOut({

    required  this.description,

    required  this.name,

    required  this.productCount,

    required  this.slug,
  });

  @JsonKey(
    
    name: r'description',
    required: true,
    includeIfNull: true,
  )


  final String? description;



  @JsonKey(
    
    name: r'name',
    required: true,
    includeIfNull: false,
  )


  final String name;



      /// Visible products in this category.
  @JsonKey(
    
    name: r'product_count',
    required: true,
    includeIfNull: false,
  )


  final int productCount;



  @JsonKey(
    
    name: r'slug',
    required: true,
    includeIfNull: false,
  )


  final String slug;





    @override
    bool operator ==(Object other) => identical(this, other) || other is CategoryOut &&
      other.description == description &&
      other.name == name &&
      other.productCount == productCount &&
      other.slug == slug;

    @override
    int get hashCode =>
        (description == null ? 0 : description.hashCode) +
        name.hashCode +
        productCount.hashCode +
        slug.hashCode;

  factory CategoryOut.fromJson(Map<String, dynamic> json) => _$CategoryOutFromJson(json);

  Map<String, dynamic> toJson() => _$CategoryOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

