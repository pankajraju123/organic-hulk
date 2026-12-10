//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'default_variant.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class DefaultVariant {
  /// Returns a new [DefaultVariant] instance.
  DefaultVariant({

    required  this.availableQuantity,

    required  this.id,

    required  this.inStock,

    required  this.name,

    required  this.price,
  });

          // minimum: 0
  @JsonKey(
    
    name: r'available_quantity',
    required: true,
    includeIfNull: false,
  )


  final int availableQuantity;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'in_stock',
    required: true,
    includeIfNull: false,
  )


  final bool inStock;



      /// Pack size / option label, e.g. `1 kg`.
  @JsonKey(
    
    name: r'name',
    required: true,
    includeIfNull: false,
  )


  final String name;



  @JsonKey(
    
    name: r'price',
    required: true,
    includeIfNull: false,
  )


  final Money price;





    @override
    bool operator ==(Object other) => identical(this, other) || other is DefaultVariant &&
      other.availableQuantity == availableQuantity &&
      other.id == id &&
      other.inStock == inStock &&
      other.name == name &&
      other.price == price;

    @override
    int get hashCode =>
        availableQuantity.hashCode +
        id.hashCode +
        inStock.hashCode +
        name.hashCode +
        price.hashCode;

  factory DefaultVariant.fromJson(Map<String, dynamic> json) => _$DefaultVariantFromJson(json);

  Map<String, dynamic> toJson() => _$DefaultVariantToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

