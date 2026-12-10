//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/money.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_variant.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminVariant {
  /// Returns a new [AdminVariant] instance.
  AdminVariant({

    required  this.available,

    required  this.id,

    required  this.isActive,

    required  this.name,

    required  this.onHand,

    required  this.options,

    required  this.price,

    required  this.reserved,

    required  this.sku,
  });

      /// on_hand − reserved, never negative.
  @JsonKey(
    
    name: r'available',
    required: true,
    includeIfNull: false,
  )


  final int available;



  @JsonKey(
    
    name: r'id',
    required: true,
    includeIfNull: false,
  )


  final String id;



  @JsonKey(
    
    name: r'is_active',
    required: true,
    includeIfNull: false,
  )


  final bool isActive;



  @JsonKey(
    
    name: r'name',
    required: true,
    includeIfNull: false,
  )


  final String name;



  @JsonKey(
    
    name: r'on_hand',
    required: true,
    includeIfNull: false,
  )


  final int onHand;



  @JsonKey(
    
    name: r'options',
    required: true,
    includeIfNull: false,
  )


  final Map<String, Object> options;



  @JsonKey(
    
    name: r'price',
    required: true,
    includeIfNull: false,
  )


  final Money price;



      /// Held by unpaid online orders.
  @JsonKey(
    
    name: r'reserved',
    required: true,
    includeIfNull: false,
  )


  final int reserved;



  @JsonKey(
    
    name: r'sku',
    required: true,
    includeIfNull: false,
  )


  final String sku;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminVariant &&
      other.available == available &&
      other.id == id &&
      other.isActive == isActive &&
      other.name == name &&
      other.onHand == onHand &&
      other.options == options &&
      other.price == price &&
      other.reserved == reserved &&
      other.sku == sku;

    @override
    int get hashCode =>
        available.hashCode +
        id.hashCode +
        isActive.hashCode +
        name.hashCode +
        onHand.hashCode +
        options.hashCode +
        price.hashCode +
        reserved.hashCode +
        sku.hashCode;

  factory AdminVariant.fromJson(Map<String, dynamic> json) => _$AdminVariantFromJson(json);

  Map<String, dynamic> toJson() => _$AdminVariantToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

