//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'category_ref.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CategoryRef {
  /// Returns a new [CategoryRef] instance.
  CategoryRef({

    required  this.name,

    required  this.slug,
  });

  @JsonKey(
    
    name: r'name',
    required: true,
    includeIfNull: false,
  )


  final String name;



  @JsonKey(
    
    name: r'slug',
    required: true,
    includeIfNull: false,
  )


  final String slug;





    @override
    bool operator ==(Object other) => identical(this, other) || other is CategoryRef &&
      other.name == name &&
      other.slug == slug;

    @override
    int get hashCode =>
        name.hashCode +
        slug.hashCode;

  factory CategoryRef.fromJson(Map<String, dynamic> json) => _$CategoryRefFromJson(json);

  Map<String, dynamic> toJson() => _$CategoryRefToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

